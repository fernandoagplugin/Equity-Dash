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


def safe_float(val, default: float = 0.0) -> float:
    try:
        if val is None or (isinstance(val, float) and math.isnan(val)):
            return default
        num = float(val)
        return default if math.isnan(num) or math.isinf(num) else num
    except Exception:
        return default


def formatar_moeda(valor: float, moeda: str) -> str:
    val_limpo = safe_float(valor, 0.0)
    if moeda == "USD":
        return f"US$ {val_limpo:.2f}"
    return f"R$ {val_limpo:.2f}"


def calcular_fcd_lpa(lpa_base: float, cresc_5a: float, ke: float, g_perp: float) -> float:
    """
    Calcula o valor intrínseco por ação via FCD em 2 estágios (5 anos de crescimento
    com desaceleração linear até a perpetuidade, descontado pelo custo de capital próprio Ke).
    """
    if lpa_base <= 0 or ke <= g_perp:
        return 0.0

    valor_presente_fluxos = 0.0
    lpa_proj = lpa_base

    for ano in range(1, 6):
        fator_passo = (ano - 1) / 5.0
        taxa_ano = cresc_5a * (1 - fator_passo) + g_perp * fator_passo
        lpa_proj = lpa_proj * (1 + taxa_ano)
        valor_presente_fluxos += lpa_proj / ((1 + ke) ** ano)

    lpa_ano_6 = lpa_proj * (1 + g_perp)
    valor_terminal = lpa_ano_6 / (ke - g_perp)
    vp_terminal = valor_terminal / ((1 + ke) ** 5)

    return safe_float(valor_presente_fluxos + vp_terminal, 0.0)


# 1. Configurações da Página
LOGO_SIDEBAR_PATH = BASE_DIR / "Icone" / "EquityDash Logo.png"
LOGO_HEADER_B64 = carregar_imagem_base64("Icone/EquityDash Horizontal.png")

st.set_page_config(
    page_title="EquityDash Ultra v7.22",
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
                    <path d="M84 16H118C142 16 156 30 152 51C148 72 129 86 105 86H71L84 16ZM95 30L86 72H105C121 72 133 63 136 51C138 39 130 30 114 30H9
