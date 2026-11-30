from pathlib import Path
import base64
import math
import mimetypes
import time
import pandas as pd
import streamlit as st
import yfinance as yf

BASE_DIR = Path(__file__).resolve().parent


@st.cache_data(show_spinner=False)
def carregar_imagem_base64(rel_path: str) -> str:
    caminho = BASE_DIR / rel_path
    if not caminho.exists():
        return ""
    mime_type, _ = mimetypes.guess_type(str(caminho))
    if not mime_type:
        ext = caminho.suffix.lower()
        mime_type = "image/jpeg" if ext in [".jpg", ".jpeg"] else "image/png"
    encoded = base64.b64encode(caminho.read_bytes()).decode("utf-8")
    return f"data:{mime_type};base64,{encoded}"


def formatar_moeda(valor: float, moeda: str) -> str:
    if moeda == "USD":
        return f"US$ {valor:.2f}"
    return f"R$ {valor:.2f}"


# 1. Configurações da Página
LOGO_SIDEBAR_PATH = BASE_DIR / "Icone" / "EquityDash Logo.png"
LOGO_HEADER_B64 = carregar_imagem_base64("Icone/EquityDash Horizontal.png")

st.set_page_config(
    page_title="EquityDash Ultra v7.20",
    page_icon=str(LOGO_SIDEBAR_PATH) if LOGO_SIDEBAR_PATH.exists() else "📈",
    layout="wide",
)

if "ed_splash_done" not in st.session_state:
    st.session_state.ed_splash_done = False

# --- CSS Equilibrado, Anti-Dark Mode e Animação de Abertura ---
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800;900&display=swap');

    :root {
        color-scheme: light;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        background-color: #f8f9fa;
        color: #0f172a;
    }

    /* Splash Screen na cor do logo (1x por sessão) */
    .ed-splash-screen {
        position: fixed;
        inset: 0;
        z-index: 999999;
        background: linear-gradient(160deg, #20B2AA 0%, #00897B 100%);
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 24px;
    }

    @keyframes edInitialsIn {
        0% {
            opacity: 0;
            transform: translateY(20px) scale(0.84) skewX(-8deg);
        }
        70% {
            opacity: 1;
            transform: translateY(-3px) scale(1.04) skewX(-8deg);
        }
        100% {
            opacity: 1;
            transform: translateY(0px) scale(1) skewX(-8deg);
        }
    }

    @keyframes edBrandNameIn {
        0%, 45% {
            opacity: 0;
            transform: translateY(14px) skewX(-6deg);
        }
        100% {
            opacity: 1;
            transform: translateY(0px) skewX(-6deg);
        }
    }

    .ed-initials-wrap {
        display: flex;
        align-items: center;
        justify-content: center;
        animation: edInitialsIn 0.75s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }

    .ed-brand-name {
        margin-top: 10px;
        color: #FFFFFF !important;
        font-size: 1.8rem;
        font-weight: 900;
        font-style: italic;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        text-shadow: 0 2px 10px rgba(0, 0, 0, 0.16);
        animation: edBrandNameIn 1.4s ease-out forwards;
    }

    @media (prefers-reduced-motion: reduce) {
        .ed-initials-wrap, .ed-brand-name {
            animation: none !important;
            opacity: 1 !important;
            transform: none !important;
        }
    }

    .main-header {
        background-color: #20B2AA;
        padding: 15px;
        border-radius: 12px;
        text-align: center;
        margin-bottom: 20px;
    }

    .header-logo {
        width: 100%;
        max-width: 450px;
        height: auto;
        display: block;
        margin: 0 auto;
    }

    /* Cartão compacto, limpo e com contraste garantido no Dark Mode */
    .card-equity {
        background-color: #ffffff !important;
        color: #0f172a !important;
        padding: 12px;
        border-radius: 16px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 4px 10px rgba(0,0,0,0.03);
        text-align: center;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        height: 390px;
    }

    .card-equity,
    .card-equity div,
    .card-equity span,
    .card-equity b,
    .card-equity strong {
        opacity: 1 !important;
    }

    .stock-price {
        color: #0f172a !important;
        font-size: 16px;
        font-weight: 700;
    }

    .badge-buy {
        background-color: #dcfce7 !important;
        color: #15803d !important;
        padding: 3px 8px;
        border-radius: 10px;
        font-weight: 700;
        font-size: 10px;
        display: inline-block;
        margin-top: 3px;
    }

    .badge-wait {
        background-color: #fef3c7 !important;
        color: #92400e !important;
        padding: 3px 8px;
        border-radius: 10px;
        font-weight: 700;
        font-size: 10px;
        display: inline-block;
        margin-top: 3px;
    }

    .badge-error {
        background-color: #fee2e2 !important;
        color: #991b1b !important;
        padding: 3px 8px;
        border-radius: 10px;
        font-weight: 700;
        font-size: 10px;
        display: inline-block;
        margin-top: 3px;
    }

    .label-text {
        color: #475569 !important;
        font-size: 9px;
        text-transform: uppercase;
        letter-spacing: 1px;
        font-weight: 700;
    }

    .box-valuation {
        margin-top: 4px;
        text-align: left;
        background-color: #f8fafc !important;
        color: #1e293b !important;
        padding: 4px 6px;
        border-radius: 6px;
        font-size: 10px;
        border: 1px solid #e2e8f0;
    }

    /* Box IPCA */
    .box-ipca {
        background-color: #f0f9ff !important;
        color: #0f172a !important;
        border-left: 3px solid #0284c7;
        padding: 5px 6px;
        border-radius: 6px;
        margin-top: 5px;
        font-size: 10px;
        text-align: left;
    }

    /* Box Métricas Base */
    .box-base {
        background-color: #f8fafc !important;
        color: #1e293b !important;
        border: 1px solid #e2e8f0;
        padding: 5px 6px;
        border-radius: 6px;
        margin-top: 5px;
        font-size: 9.5px;
        text-align: left;
    }

    .grid-base {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 3px;
        color: #334155 !important;
    }

    .grid-base div {
        color: #334155 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Abertura Animada (1x por sessão) ---
if not st.session_state.ed_splash_done:
    splash_box = st.empty()
    splash_box.markdown(
        """
        <div class="ed-splash-screen">
            <div class="ed-initials-wrap">
                <svg width="160" height="98" viewBox="0 0 180 100" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M18 16H74L70 30H34L30 43H62L58 57H26L21 72H59L55 86H4L18 16Z" fill="#FFFFFF"/>
                    <path d="M84 16H118C142 16 156 30 152 51C148 72 129 86 105 86H71L84 16ZM95 30L86 72H105C121 72 133 63 136 51C138 39 130 30 114 30H95Z" fill="#FFFFFF"/>
                    <rect x="95" y="56" width="6" height="10" rx="1" fill="#FFFFFF"/>
                    <rect x="104" y="51" width="6" height="15" rx="1" fill="#FFFFFF"/>
                    <rect x="113" y="45" width="6" height="21" rx="1" fill="#FFFFFF"/>
                    <path d="M92 68C104 65 116 56 125 43M125 43H117M125 43V51" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
            </div>
            <div class="ed-brand-name">EQUITY DASH</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    time.sleep(1.35)
    splash_box.empty()
    st.session_state.ed_splash_done = True
    st.rerun()

if LOGO_SIDEBAR_PATH.exists():
    st.sidebar.image(str(LOGO_SIDEBAR_PATH), use_container_width=True)

if LOGO_HEADER_B64:
    st.markdown(f'<div class="main-header"><img src="{LOGO_HEADER_B64}" class="header-logo"></div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="main-header"><h2 style="color:white; margin:0;">EquityDash</h2></div>', unsafe_allow_html=True)

# 2. Ativos Configurados
acoes_config = {
    "AXIA3.SA": {"cor": "#3bb54a", "logo_path": "LOGOS/AXIA.jpeg", "moeda": "BRL", "tipo": "dividendo"},
    "CPLE3.SA": {"cor": "#2d3e50", "logo_path": "LOGOS/COPEL.png", "moeda": "BRL", "tipo": "dividendo"},
    "ITSA4.SA": {"cor": "#ec7000", "logo_path": "LOGOS/Itausa.png", "moeda": "BRL", "tipo": "dividendo"},
    "PSSA3.SA": {"cor": "#0047bb", "logo_path": "LOGOS/porto-seguro.png", "moeda": "BRL", "tipo": "dividendo"},
    "NU": {"cor": "#820AD1", "logo_path": "LOGOS/NU.png", "moeda": "USD", "tipo": "growth"},
}

for ticker, conf in acoes_config.items():
    conf["logo_b64"] = carregar_imagem_base64(conf["logo_path"])

# 3. Sidebar
st.sidebar.title("⚙️ Parâmetros de Valuation")
yield_valor_br = st.sidebar.select_slider(
    "Yield Alvo BR (Bazin) %",
    options=[round(x * 0.1, 1) for x in range(60, 125, 5)],
    value=6.0,
)
yield_alvo_br = yield_valor_br / 100

st.sidebar.markdown("---")
st.sidebar.title("🏛️ Renda Fixa (Benchmark)")
taxa_ntnb = st.sidebar.number_input("Tesouro IPCA+ 10 Anos (%)", min_value=0.0, max_value=15.0, value=6.20, step=0.1)


# 4. Engine de Dados Inteligente com Sanidade de Escala (corrige distorções de VPA/LPA no Yahoo BR)
@st.cache_data(ttl=600)
def get_live_data():
    tickers = list(acoes_config.keys())
    results = {}
    um_ano_atras = pd.Timestamp.now(tz="UTC") - pd.DateOffset(years=1)

    for t in tickers:
        preco, lpa, vpa, divs_12m = 0.0, 0.0, 0.0, 0.0
        try:
            tk = yf.Ticker(t)

            hist = tk.history(period="5d")
            if not hist.empty:
                preco = float(hist["Close"].iloc[-1])

            divs = tk.dividends
            if not divs.empty:
                divs.index = pd.to_datetime(divs.index, utc=True)
                divs_12m = float(divs[divs.index >= um_ano_atras].sum())

            info = tk.info or {}

            # 1) Deriva LPA prioritariamente pelo P/L (evita erro de escala/desdobramento do Yahoo)
            pe = info.get("trailingPE") or info.get("forwardPE")
            raw_lpa = info.get("trailingEps") or info.get("epsTrailingTwelveMonths") or info.get("forwardEps") or 0
            if preco > 0 and pe and 0 < float(pe) < 150:
                lpa = preco / float(pe)
            elif raw_lpa and float(raw_lpa) > 0:
                # Trava de sanidade: P/L implícito precisa estar entre 1x e 150x
                if preco <= 0 or (1.0 <= (preco / float(raw_lpa)) <= 150.0):
                    lpa = float(raw_lpa)

            # 2) Deriva VPA prioritariamente pelo P/VP (corrige bug clássico do Yahoo em PSSA3/seguradoras)
            pb = info.get("priceToBook")
            raw_vpa = info.get("bookValue") or 0
            if preco > 0 and pb and 0.1 < float(pb) < 30:
                vpa = preco / float(pb)
            elif raw_vpa and float(raw_vpa) > 0:
                # Trava de sanidade: P/VP implícito precisa estar entre 0.1x e 30x
                if preco <= 0 or (0.1 <= (preco / float(raw_vpa)) <= 30.0):
                    vpa = float(raw_vpa)

            # Fallbacks específicos para AXIA3.SA
            if t == "AXIA3.SA":
                if lpa == 0:
                    lpa = 3.97
                if vpa == 0:
                    vpa = 41.92
                if divs_12m == 0:
                    divs_12m = 2.80

        except Exception as e:
            print(f"Erro ao buscar {t}: {e}")
            if t == "AXIA3.SA":
                lpa, vpa, divs_12m = 3.97, 41.92, 2.80

        results[t] = {"p": preco, "lpa": lpa, "vpa": vpa, "div_pagos": divs_12m}

    return results


market_data = get_live_data()

# 5. Renderização em Colunas Limpas e Proporcionadas
cols = st.columns(len(acoes_config))

for i, ticker in enumerate(acoes_config.keys()):
    conf = acoes_config[ticker]
    dados = market_data[ticker]
    moeda = conf.get("moeda", "BRL")
    tipo_ativo = conf.get("tipo", "dividendo")

    price = dados["p"]
    lpa = dados["lpa"]
    vpa = dados["vpa"]
    div_pagos = dados["div_pagos"]

    logo_html = (
        f'<img src="{conf["logo_b64"]}" style="max-width:80px; height:30px; margin:auto; object-fit:contain;">'
        if conf.get("logo_b64")
        else f'<div style="font-weight:700; font-size:12px; color:{conf["cor"]}; height:30px; display:flex; align-items:center; justify-content:center;">{ticker.replace(".SA", "")}</div>'
    )

    if price > 0 and (lpa > 0 or vpa > 0 or div_pagos > 0):
        t_bazin = (div_pagos / yield_alvo_br) if (tipo_ativo == "dividendo" and yield_alvo_br > 0 and div_pagos > 0) else 0
        t_graham = math.sqrt(max(0, 22.5 * lpa * vpa)) if (lpa > 0 and vpa > 0) else 0

        peso_b = 0.8 if ticker in ["PSSA3.SA", "CPLE3.SA", "AXIA3.SA"] else 0.5

        if tipo_ativo == "growth":
            teto = t_graham
        elif t_bazin > 0 and t_graham > 0:
            teto = (t_bazin * peso_b) + (t_graham * (1 - peso_b))
        elif t_bazin > 0:
            teto = t_bazin
        elif t_graham > 0:
            teto = t_graham
        else:
            teto = 0

        margem = ((teto - price) / teto) * 100 if teto > 0 else 0
        if teto <= 0:
            badge_html = '<span class="badge-wait">Sem Teto</span>'
        elif margem > 0:
            badge_html = f'<span class="badge-buy">{margem:.1f}%</span>'
        else:
            badge_html = f'<span class="badge-wait">{margem:.1f}%</span>'

        ey_real = (lpa / price) * 100 if lpa > 0 and price > 0 else 0
        spread_ntnb = ey_real - taxa_ntnb
        cor_spread = "#15803d" if spread_ntnb >= 0 else "#b91c1c"
        sinal_spread = "+" if spread_ntnb >= 0 else ""

        pl = price / lpa if lpa > 0 else 0
        pvp = price / vpa if vpa > 0 else 0

        sub_label = f"{ticker} • NYSE" if moeda == "USD" else ticker
        bazin_display = (
            '<span style="color:#64748b; font-style:italic;">N/A (Growth)</span>'
            if tipo_ativo == "growth"
            else f'<b style="color:#0f172a;">{formatar_moeda(t_bazin, moeda)}</b>'
        )
        graham_display = (
            f'<b style="color:#0f172a;">{formatar_moeda(t_graham, moeda)}</b>'
            if t_graham > 0
            else '<span style="color:#64748b;">N/D</span>'
        )
        teto_display = (
            f'<b style="color:#1e3a8a;">{formatar_moeda(teto, moeda)}</b>'
            if teto > 0
            else '<span style="color:#64748b;">N/D</span>'
        )

        ey_label = "Earnings Yield (USD)" if moeda == "USD" else "IPCA +"
        spread_line = (
            '<div style="color: #475569 !important; font-size: 9px; font-weight: 600; margin-top: 1px;">Ativo Growth • Cotação NYSE</div>'
            if moeda == "USD"
            else f'<div style="color: {cor_spread} !important; font-size: 9px; font-weight: 600; margin-top: 1px;">{sinal_spread}{spread_ntnb:.2f}% vs NTN-B</div>'
        )

        card_html = f"""<div class="card-equity">
<div>
{logo_html}
<div class="label-text" style="margin-top:4px;">{sub_label}</div>
<div class="stock-price">{formatar_moeda(price, moeda)}</div>
{badge_html}
</div>
<div>
<div class="box-valuation">
<span style="color:#1e293b;">Bazin: {bazin_display}</span><br>
<span style="color:#1e293b;">Graham: {graham_display}</span><br>
<span style="color:#1e293b;">Teto: {teto_display}</span>
</div>
<div class="box-base">
<div style="font-weight:700; color:#334155 !important; margin-bottom:2px; border-bottom:1px solid #e2e8f0; padding-bottom:1px;">📋 Métricas Base</div>
<div class="grid-base">
<div>LPA: <b style="color:#0f172a;">{formatar_moeda(lpa, moeda)}</b></div>
<div>VPA: <b style="color:#0f172a;">{formatar_moeda(vpa, moeda)}</b></div>
<div>Prov 12M: <b style="color:#0f172a;">{formatar_moeda(div_pagos, moeda)}</b></div>
<div>P/L: <b style="color:#0f172a;">{pl:.1f}x</b> | P/VP: <b style="color:#0f172a;">{pvp:.2f}x</b></div>
</div>
</div>
<div class="box-ipca">
<div style="color: #0369a1 !important; font-weight: 700; margin-bottom: 1px;">📊 Retorno Implícito</div>
<div style="font-size: 10.5px; font-weight: 700; color: #0f172a !important;">{ey_label} {ey_real:.2f}%</div>
{spread_line}
</div>
</div>
</div>"""

    else:
        card_html = f"""<div class="card-equity">
<div>
{logo_html}
<div class="label-text" style="margin-top:4px;">{ticker}</div>
<div class="stock-price">{formatar_moeda(price, moeda)}</div>
<span class="badge-error">Sem Dados</span>
</div>
<div>
<div class="box-base" style="color:#475569 !important;">Aguardando dados...</div>
<div class="box-ipca" style="color:#475569 !important;">Aguardando preço...</div>
</div>
</div>"""

    with cols[i]:
        st.markdown(card_html, unsafe_allow_html=True)
