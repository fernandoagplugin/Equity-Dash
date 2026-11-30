import time
import streamlit as st

# --- 1. INICIALIZAÇÃO DO SPLASH NA SESSÃO ---
if "ed_splash_done" not in st.session_state:
    st.session_state.ed_splash_done = False

# --- 2. CSS: SPLASH DO LOGO + CONTRASTE CONTRA DARK MODE ---
st.markdown("""
    <style>
    :root {
        color-scheme: light;
    }

    /* Splash screen na cor do logo */
    .ed-splash-screen {
        position: fixed;
        inset: 0;
        z-index: 999999;
        background: linear-gradient(160deg, #00BFA5 0%, #009688 100%);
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
            transform: translateY(18px) scale(0.86) skewX(-8deg);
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
        font-size: 1.75rem;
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

    /* Garante contraste nas caixas de cada ação mesmo no Dark Mode */
    .stock-card,
    .stock-card * {
        color: #16202A !important;
    }

    .stock-card {
        background-color: #FFFFFF !important;
        border: 1px solid #DCE5E8 !important;
        border-radius: 14px !important;
        padding: 14px 16px !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05) !important;
    }

    .stock-card .ticker-badge {
        color: #00796B !important;
        font-weight: 800 !important;
    }

    .stock-card .muted-label {
        color: #4A5A68 !important;
    }
    </style>
""", unsafe_allow_html=True)

# --- 3. EXECUÇÃO DA ANIMAÇÃO (1X POR SESSÃO) ---
if not st.session_state.ed_splash_done:
    splash_box = st.empty()
    splash_box.markdown("""
        <div class="ed-splash-screen">
            <div class="ed-initials-wrap">
                <svg width="150" height="92" viewBox="0 0 180 100" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <!-- Letra E estilizada -->
                    <path d="M18 16H74L70 30H34L30 43H62L58 57H26L21 72H59L55 86H4L18 16Z" fill="#FFFFFF"/>
                    <!-- Letra D com barras e seta de crescimento -->
                    <path d="M84 16H118C142 16 156 30 152 51C148 72 129 86 105 86H71L84 16ZM95 30L86 72H105C121 72 133 63 136 51C138 39 130 30 114 30H95Z" fill="#FFFFFF"/>
                    <!-- Barras dentro do D -->
                    <rect x="95" y="56" width="6" height="10" rx="1" fill="#FFFFFF"/>
                    <rect x="104" y="51" width="6" height="15" rx="1" fill="#FFFFFF"/>
                    <rect x="113" y="45" width="6" height="21" rx="1" fill="#FFFFFF"/>
                    <!-- Seta ascendente -->
                    <path d="M92 68C104 65 116 56 125 43M125 43H117M125 43V51" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
            </div>
            <div class="ed-brand-name">EQUITY DASH</div>
        </div>
    """, unsafe_allow_html=True)
    time.sleep(1.4)
    splash_box.empty()
    st.session_state.ed_splash_done = True
    st.rerun()
