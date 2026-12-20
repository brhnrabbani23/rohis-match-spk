import streamlit as st
import streamlit.components.v1 as components
import mysql.connector
import pandas as pd
import numpy as np
import io
import re
import time
import datetime
import altair as alt

try:
    from scipy.optimize import milp, LinearConstraint, Bounds
    from scipy.stats import spearmanr
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False

# ---------------------------------------------------------
# 1. KONFIGURASI HALAMAN & TEMA ROHIS BLUE ELEGANT
# ---------------------------------------------------------
st.set_page_config(page_title="ROHIS-MATCH", page_icon="🕌", layout="wide")

st.markdown("""
<style>
    /* =====================================================
       ROHIS-MATCH BLUE ELEGANT THEME
       Put global Streamlit theme in .streamlit/config.toml.
       CSS below only polishes layout, cards, tables, sidebar,
       and Islamic geometric identity.
       ===================================================== */

    :root {
        --rm-bg: #F7FBFF;
        --rm-sidebar: #DCEBFF;
        --rm-sidebar-soft: #EFF6FF;
        --rm-card: #FFFFFF;
        --rm-card-soft: #F0F7FF;
        --rm-primary: #2563EB;
        --rm-primary-dark: #1E3A8A;
        --rm-primary-soft: #DBEAFE;
        --rm-sky: #0EA5E9;
        --rm-gold: #D97706;
        --rm-text: #102A43;
        --rm-muted: #64748B;
        --rm-border: #BFDBFE;
        --rm-border-strong: #93C5FD;
        --rm-danger: #EF4444;
    }

    /* ===== GLOBAL RESET & BASE ===== */
    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at top right, rgba(37,99,235,0.10), transparent 28%),
            linear-gradient(180deg, #F7FBFF 0%, #FFFFFF 55%, #F8FBFF 100%) !important;
    }

    [data-testid="stSidebar"] {
        background:
            linear-gradient(180deg, #DCEBFF 0%, #EFF6FF 45%, #FFFFFF 100%) !important;
        border-right: 1px solid var(--rm-border) !important;
        box-shadow: 10px 0 32px rgba(30,58,138,0.06) !important;
    }

    html, body, p, label, button, input, textarea, select, [data-testid="stMarkdownContainer"] {
        color: var(--rm-text) !important;
        font-family: 'Segoe UI', 'Inter', Arial, sans-serif !important;
    }

    h1, h2, h3, h4, h5, h6 {
        color: var(--rm-primary-dark) !important;
        letter-spacing: -0.02em !important;
    }

    /* FIX: tombol tutup/buka sidebar Streamlit memakai font ikon Material.
       Jangan sampai berubah menjadi tulisan seperti keyboard_double_arrow. */
    .material-symbols-rounded,
    .material-symbols-outlined,
    .material-icons,
    span[class*="material-symbols"],
    span[class*="Material"],
    [data-testid="collapsedControl"] span,
    [data-testid="stSidebarCollapseButton"] span,
    [data-testid="stSidebarCollapsedControl"] span,
    button[aria-label*="sidebar"] span,
    button[title*="sidebar"] span {
        font-family: 'Material Symbols Rounded', 'Material Symbols Outlined', 'Material Icons' !important;
        font-weight: normal !important;
        font-style: normal !important;
        font-size: 22px !important;
        line-height: 1 !important;
        letter-spacing: normal !important;
        text-transform: none !important;
        display: inline-block !important;
        white-space: nowrap !important;
        word-wrap: normal !important;
        direction: ltr !important;
        -webkit-font-feature-settings: 'liga' !important;
        -webkit-font-smoothing: antialiased !important;
        font-feature-settings: 'liga' !important;
        color: var(--rm-primary) !important;
    }

    [data-testid="collapsedControl"],
    [data-testid="stSidebarCollapseButton"],
    [data-testid="stSidebarCollapsedControl"] {
        color: var(--rm-primary) !important;
        max-width: 44px !important;
        overflow: hidden !important;
    }

    /* Scrollbar */
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: #EFF6FF; }
    ::-webkit-scrollbar-thumb { background: #93C5FD; border-radius: 99px; }
    ::-webkit-scrollbar-thumb:hover { background: #60A5FA; }

    /* Main container spacing */
    .block-container {
        padding-top: 1.2rem !important;
        padding-bottom: 2rem !important;
    }

    /* Hide deploy button */
    .stDeployButton {display:none;}

    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    div[data-testid="stDecoration"] {
        visibility: hidden !important;
    }

    /* ===== SIDEBAR STYLING ===== */
    section[data-testid="stSidebar"] > div:first-child {
        padding-top: 0 !important;
    }
    div[data-testid="stSidebarUserContent"] {
        padding-top: 0 !important;
    }
    div[data-testid="stSidebarUserContent"] label,
    div[data-testid="stSidebarUserContent"] p {
        color: #475569 !important;
        font-size: 13px !important;
    }

    section[data-testid="stSidebar"] .stButton > button {
        width: 100% !important;
        min-height: 42px !important;
        justify-content: flex-start !important;
        text-align: left !important;
        padding: 9px 12px !important;
        margin: 3px 0 !important;
        border-radius: 12px !important;
        font-size: 13px !important;
        transition: all .18s ease !important;
        box-shadow: none !important;
    }
    section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
        background: rgba(255,255,255,0.48) !important;
        color: #1E3A8A !important;
        border: 1px solid transparent !important;
    }
    section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
        background: #FFFFFF !important;
        color: var(--rm-primary) !important;
        border: 1px solid var(--rm-border-strong) !important;
        transform: translateX(2px);
    }
    section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, var(--rm-primary), var(--rm-primary-dark)) !important;
        color: #FFFFFF !important;
        border: 1px solid var(--rm-primary) !important;
        border-left: 4px solid var(--rm-sky) !important;
        font-weight: 700 !important;
        box-shadow: 0 8px 22px rgba(37,99,235,0.20) !important;
    }
    section[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #1D4ED8, #172554) !important;
        color: #FFFFFF !important;
        border-color: var(--rm-primary-dark) !important;
        border-left-color: var(--rm-gold) !important;
    }

    /* Fallback radio */
    section[data-testid="stSidebar"] [data-testid="stRadio"] label {
        background: transparent !important;
        border: 1px solid transparent !important;
        border-radius: 12px !important;
        padding: 9px 12px !important;
        margin: 4px 0 !important;
        width: 100% !important;
    }
    section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: #FFFFFF !important;
        border-color: var(--rm-border) !important;
    }
    section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
        background: #FFFFFF !important;
        border-color: var(--rm-primary) !important;
        border-left: 4px solid var(--rm-primary) !important;
        color: var(--rm-primary) !important;
        font-weight: 700 !important;
    }
    section[data-testid="stSidebar"] [data-testid="stRadio"] label > div:first-child {
        display: none !important;
    }

    /* ===== BUTTONS ===== */
    button[kind="primary"] {
        background: linear-gradient(135deg, var(--rm-primary), var(--rm-primary-dark)) !important;
        color: #FFFFFF !important;
        border: 1px solid var(--rm-primary) !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        min-height: 44px !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 8px 20px rgba(37,99,235,0.16) !important;
    }
    button[kind="primary"]:hover {
        background: linear-gradient(135deg, #1D4ED8, #172554) !important;
        color: #FFFFFF !important;
        border-color: #172554 !important;
        transform: translateY(-1px);
    }

    button[kind="secondary"] {
        background-color: #FFFFFF !important;
        color: var(--rm-primary) !important;
        border: 1px solid var(--rm-border) !important;
        border-radius: 10px !important;
        min-height: 44px !important;
    }
    button[kind="secondary"]:hover {
        background-color: #EFF6FF !important;
        color: var(--rm-primary-dark) !important;
        border-color: var(--rm-primary) !important;
    }

    /* ===== INPUT, SELECT, TEXTAREA ===== */
    div[data-baseweb="input"] input,
    div[data-baseweb="textarea"] textarea,
    div[data-baseweb="select"] div {
        background-color: #FFFFFF !important;
        border-color: var(--rm-border) !important;
        color: var(--rm-text) !important;
        border-radius: 10px !important;
    }
    div[data-baseweb="input"]:focus-within,
    div[data-baseweb="select"]:focus-within,
    div[data-baseweb="textarea"]:focus-within {
        border-color: var(--rm-primary) !important;
        box-shadow: 0 0 0 3px rgba(37,99,235,0.10) !important;
    }
    div[data-baseweb="popover"] {
        background-color: #FFFFFF !important;
        border: 1px solid var(--rm-border) !important;
        color: var(--rm-text) !important;
        box-shadow: 0 14px 30px rgba(15,23,42,0.12) !important;
    }
    li[role="option"]:hover {
        background-color: #EFF6FF !important;
    }

    /* ===== METRICS ===== */
    div[data-testid="stMetricValue"] {
        color: var(--rm-primary-dark) !important;
        font-size: 28px !important;
        font-weight: 800 !important;
    }
    div[data-testid="stMetricLabel"] {
        color: #475569 !important;
        font-size: 12px !important;
    }
    div[data-testid="stMetricDelta"] {
        color: var(--rm-primary) !important;
    }
    [data-testid="stMetric"] {
        background: #FFFFFF !important;
        border: 1px solid var(--rm-border) !important;
        border-radius: 14px !important;
        padding: 16px 20px !important;
        box-shadow: 0 8px 24px rgba(30,58,138,0.08) !important;
    }

    /* ===== TABS ===== */
    button[data-baseweb="tab"] {
        background: transparent !important;
        color: #64748B !important;
        border-bottom: 2px solid transparent !important;
        font-size: 13px !important;
    }
    button[aria-selected="true"][data-baseweb="tab"] {
        color: var(--rm-primary) !important;
        border-bottom-color: var(--rm-primary) !important;
        font-weight: 700 !important;
        background: transparent !important;
    }
    div[data-testid="stTabs"] {
        border-bottom: 1px solid var(--rm-border) !important;
    }

    /* ===== DATAFRAME / TABLE ===== */
    [data-testid="stDataFrame"] {
        border: 1px solid var(--rm-border) !important;
        border-radius: 14px !important;
        overflow: hidden !important;
        box-shadow: 0 10px 28px rgba(30,58,138,0.08) !important;
    }
    th {
        background-color: #EAF3FF !important;
        color: #1E3A8A !important;
        font-weight: 700 !important;
        font-size: 12px !important;
        text-transform: uppercase !important;
        letter-spacing: 0.4px !important;
        border-bottom: 1px solid var(--rm-border) !important;
    }
    td {
        background-color: #FFFFFF !important;
        color: #102A43 !important;
        border-bottom: 1px solid #E2E8F0 !important;
        font-size: 13px !important;
    }
    tr:hover td {
        background-color: #F0F7FF !important;
    }
    [data-testid="stDataFrameResizable"] {
        background: #FFFFFF !important;
    }

    /* ===== ALERTS & NOTIFICATIONS ===== */
    div[data-testid="stNotification"],
    div[data-testid="stAlert"] {
        background-color: #FFFFFF !important;
        border-radius: 12px !important;
        border-color: var(--rm-border) !important;
        color: var(--rm-text) !important;
    }
    div[data-testid="stAlert"][data-baseweb="notification"] {
        border-left: 4px solid var(--rm-primary) !important;
    }

    /* ===== EXPANDER & FORMS ===== */
    details,
    [data-testid="stForm"] {
        background: #FFFFFF !important;
        border: 1px solid var(--rm-border) !important;
        border-radius: 14px !important;
        box-shadow: 0 8px 24px rgba(30,58,138,0.06) !important;
    }
    [data-testid="stForm"] {
        padding: 20px !important;
    }
    summary {
        color: var(--rm-primary-dark) !important;
        font-weight: 700 !important;
    }

    /* ===== DIALOG / MODAL ===== */
    div[role="dialog"] {
        background: #FFFFFF !important;
        border: 1px solid var(--rm-border) !important;
        border-radius: 16px !important;
        color: var(--rm-text) !important;
    }

    /* ===== DOWNLOAD BUTTON ===== */
    a[data-testid="stDownloadButton"] button {
        background: linear-gradient(135deg, var(--rm-primary), var(--rm-primary-dark)) !important;
        color: #FFFFFF !important;
        border: 1px solid var(--rm-primary) !important;
    }

    /* ===== BOLD TEXT ===== */
    strong, b {
        color: var(--rm-primary-dark) !important;
        font-weight: 800 !important;
    }

    small, [data-testid="stCaptionContainer"] {
        color: #64748B !important;
    }

    hr {
        border-color: var(--rm-border) !important;
    }

    div[data-testid="stSpinner"] {
        color: var(--rm-primary) !important;
    }

    ul[data-testid="stSelectboxVirtualDropdown"] li {
        background: #FFFFFF !important;
        color: #102A43 !important;
    }
    ul[data-testid="stSelectboxVirtualDropdown"] li:hover {
        background: #EFF6FF !important;
        color: var(--rm-primary) !important;
    }

    [data-testid="stVegaLiteChart"] {
        background: #FFFFFF !important;
        border-radius: 14px !important;
        padding: 8px !important;
        border: 1px solid var(--rm-border) !important;
        box-shadow: 0 8px 24px rgba(30,58,138,0.06) !important;
    }

    /* Utility */
    .rm-card {
        background: #FFFFFF;
        border: 1px solid var(--rm-border);
        border-radius: 14px;
        box-shadow: 0 8px 24px rgba(30,58,138,0.08);
    }
</style>
""", unsafe_allow_html=True)


st.markdown("""
<style>
    /* =====================================================
       FINAL OVERRIDE: BLUE SIDEBAR + SOFT BLUE-WHITE CANVAS
       ===================================================== */
    :root {
        --rm-bg-soft: #EAF3FF;
        --rm-bg-soft-2: #F4F9FF;
        --rm-sidebar-blue: #1E40AF;
        --rm-sidebar-blue-2: #2563EB;
        --rm-sidebar-blue-3: #0F2F74;
        --rm-white: #FFFFFF;
        --rm-text-dark: #102A43;
        --rm-muted-dark: #475569;
        --rm-border-blue: #BFDBFE;
        --rm-gold: #F59E0B;
    }

    /* Background utama tidak full putih, tapi putih kebiruan */
    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at 85% 5%, rgba(37,99,235,0.16), transparent 30%),
            linear-gradient(135deg, #EAF3FF 0%, #F4F9FF 42%, #E9F2FF 100%) !important;
    }

    /* Sidebar dibuat biru tebal/elegan */
    [data-testid="stSidebar"] {
        background:
            linear-gradient(180deg, #1E40AF 0%, #1D4ED8 48%, #0F2F74 100%) !important;
        border-right: 1px solid rgba(255,255,255,0.25) !important;
        box-shadow: 12px 0 30px rgba(30,64,175,0.22) !important;
    }

    /* Tombol sidebar: teks harus kontras */
    section[data-testid="stSidebar"] .stButton > button[kind="primary"],
    section[data-testid="stSidebar"] .stButton > button[kind="primary"] *,
    section[data-testid="stSidebar"] .stButton > button[kind="primary"] p {
        color: #1E40AF !important;
        font-weight: 800 !important;
    }

    section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
        background: rgba(255,255,255,0.10) !important;
        color: #EAF3FF !important;
        border: 1px solid rgba(255,255,255,0.18) !important;
    }

    section[data-testid="stSidebar"] .stButton > button[kind="secondary"] *,
    section[data-testid="stSidebar"] .stButton > button[kind="secondary"] p {
        color: #EAF3FF !important;
    }

    section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
        background: rgba(255,255,255,0.20) !important;
        color: #FFFFFF !important;
        border-color: rgba(255,255,255,0.42) !important;
        transform: translateX(2px);
    }

    section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background: rgba(255,255,255,0.96) !important;
        border: 1px solid rgba(255,255,255,0.88) !important;
        border-left: 5px solid #F59E0B !important;
        box-shadow: 0 12px 24px rgba(15,47,116,0.25) !important;
    }

    /* Tombol utama di area konten: kalau background biru, teks putih */
    main button[kind="primary"],
    main button[kind="primary"] *,
    main button[kind="primary"] p,
    div[data-testid="stAppViewContainer"] main .stButton > button[kind="primary"] *,
    div[data-testid="stAppViewContainer"] main .stButton > button[kind="primary"] p {
        color: #FFFFFF !important;
    }

    /* Kartu dan komponen konten tetap putih lembut, tidak silau */
    [data-testid="stMetric"],
    [data-testid="stForm"],
    details,
    [data-testid="stDataFrame"],
    [data-testid="stVegaLiteChart"] {
        background: rgba(255,255,255,0.86) !important;
        backdrop-filter: blur(8px);
    }

    .rm-card {
        background: rgba(255,255,255,0.88) !important;
    }

    /* Tombol login/logout sudah dipindah ke sidebar, jadi konten aman dari toolbar Streamlit */
    .block-container {
        padding-top: 2.4rem !important;
    }

    section[data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,0.24) !important;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. HELPER: KOMPONEN UI ISLAMI
# ---------------------------------------------------------
def render_page_header(icon: str, title: str, subtitle: str = ""):
    st.markdown(f"""
    <div style="
        background: #FFFFFF;
        border: 1px solid #BFDBFE;
        border-left: 4px solid #2563EB;
        border-radius: 10px;
        padding: 16px 20px;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        gap: 14px;
    ">
        <div style="
            width: 46px; height: 46px;
            background: #DBEAFE;
            border: 1.5px solid #3B82F6;
            border-radius: 8px;
            display: flex; align-items: center; justify-content: center;
            font-size: 22px;
            position: relative;
            flex-shrink: 0;
        ">
            {icon}
            <div style="position:absolute;top:-2px;left:-2px;width:6px;height:6px;border:1px solid #2563EB;border-radius:1px;"></div>
            <div style="position:absolute;top:-2px;right:-2px;width:6px;height:6px;border:1px solid #2563EB;border-radius:1px;"></div>
            <div style="position:absolute;bottom:-2px;left:-2px;width:6px;height:6px;border:1px solid #2563EB;border-radius:1px;"></div>
            <div style="position:absolute;bottom:-2px;right:-2px;width:6px;height:6px;border:1px solid #2563EB;border-radius:1px;"></div>
        </div>
        <div>
            <div style="font-size:17px;font-weight:600;color:#102A43;margin-bottom:3px;">{title}</div>
            <div style="font-size:12px;color:#64748B;">{subtitle}</div>
        </div>
        <div style="margin-left:auto;font-size:24px;color:#D97706;opacity:0.4;letter-spacing:6px;">❋ ✦ ❋</div>
    </div>
    """, unsafe_allow_html=True)


def render_divider_arabic():
    st.markdown("""
    <div style="display:flex;align-items:center;gap:10px;margin:8px 0 16px;">
        <div style="flex:1;height:1px;background:linear-gradient(90deg,transparent,#3B82F6,transparent);"></div>
        <span style="color:#D97706;opacity:0.5;font-size:14px;">✦</span>
        <div style="flex:1;height:1px;background:linear-gradient(90deg,transparent,#3B82F6,transparent);"></div>
    </div>
    """, unsafe_allow_html=True)


def render_card_start(title: str = "", icon: str = ""):
    header = ""
    if title:
        header = f"""
        <div style="display:flex;align-items:center;gap:8px;margin-bottom:14px;">
            <span style="font-size:15px;">{icon}</span>
            <span style="font-size:13px;font-weight:500;color:#1E293B;">{title}</span>
            <div style="margin-left:auto;width:6px;height:6px;border-radius:50%;background:#2563EB;"></div>
        </div>
        """
    st.markdown(f"""
    <div style="
        background:#FFFFFF;
        border:1px solid #BFDBFE;
        border-radius:10px;
        padding:16px;
        margin-bottom:12px;
    ">
        {header}
    """, unsafe_allow_html=True)


def render_card_end():
    st.markdown("</div>", unsafe_allow_html=True)


def render_geo_badge(label: str, color: str = "#2563EB"):
    st.markdown(f"""
    <span style="
        font-size:11px;
        background:{color}18;
        color:{color};
        border:1px solid {color}40;
        border-radius:20px;
        padding:3px 10px;
        font-weight:500;
    ">{label}</span>
    """, unsafe_allow_html=True)


def render_sidebar_logo():
    st.markdown("""
    <div style="
        padding: 10px 16px 16px;
        border-bottom: 1px solid rgba(255,255,255,0.24);
        margin-bottom: 10px;
    ">
        <div style="font-size:11px;color:#DBEAFE;letter-spacing:1.6px;margin-bottom:8px;font-weight:700;text-align:center;">
            بِسْمِ اللهِ الرَّحْمٰنِ الرَّحِيْمِ
        </div>
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:6px;">
            <div style="
                width:34px;height:34px;border-radius:12px;
                background:rgba(255,255,255,0.14);
                border:1px solid rgba(255,255,255,0.34);
                display:flex;align-items:center;justify-content:center;
                box-shadow: inset 0 0 0 1px rgba(255,255,255,0.08);
            ">
                <svg width="21" height="21" viewBox="0 0 20 20" fill="none">
                    <polygon points="10,1 12,7 18,7 13,11 15,17 10,13 5,17 7,11 2,7 8,7"
                        fill="none" stroke="#FFFFFF" stroke-width="1.3"/>
                    <circle cx="10" cy="10" r="2.4" fill="#F59E0B" opacity="0.95"/>
                </svg>
            </div>
            <div>
                <div style="font-size:19px;font-weight:800;color:#FFFFFF;letter-spacing:1px;line-height:1;">
                    ROHIS-MATCH
                </div>
                <div style="font-size:11px;color:#FCD34D;font-weight:800;margin-top:5px;">
                    SMPN 87 Jakarta
                </div>
            </div>
        </div>
        <div style="
            height:4px;
            background: repeating-linear-gradient(
                90deg,
                #FFFFFF 0px, #FFFFFF 18px,
                #93C5FD 18px, #93C5FD 34px,
                #F59E0B 34px, #F59E0B 46px
            );
            opacity:0.90;
            border-radius:99px;
            margin-top:14px;
        "></div>
    </div>
    """, unsafe_allow_html=True)


def render_sidebar_menu(menu_items, key_prefix="menu"):
    """Render menu sidebar dalam bentuk kotak tombol, bukan radio bullet."""
    active_menu = st.session_state.get('menu_aktif') or menu_items[0]
    if active_menu not in menu_items:
        active_menu = menu_items[0]
        st.session_state['menu_aktif'] = active_menu

    for idx, item in enumerate(menu_items):
        is_active = active_menu == item
        button_type = "primary" if is_active else "secondary"
        safe_key = f"{key_prefix}_{idx}_{item.replace(' ', '_').replace('⭐','star').replace('🏠','home').replace('👥','people').replace('📝','input').replace('⚙️','settings')}"
        if st.button(item, key=safe_key, type=button_type, use_container_width=True):
            if st.session_state.get('menu_aktif') != item:
                catat_log(f"Membuka halaman {item}")
            st.session_state['menu_aktif'] = item
            st.session_state['_auto_close_sidebar'] = True
            st.rerun()


def render_sidebar_access_note(mode="public"):
    if mode == "login":
        title = "Portal Login Khusus"
        desc = "Halaman ini hanya digunakan oleh Pembina dan Pengurus untuk mengelola data, input penilaian, dan melihat hasil rekomendasi."
        icon = "🔐"
        border = "#F59E0B"
    else:
        title = "Akses Pengguna"
        desc = "Menu publik dapat dilihat tanpa akun. Login hanya untuk Pengurus dan Pembina Rohis."
        icon = "👥"
        border = "#F59E0B"
    st.markdown(f"""
    <div style="background:rgba(255,255,255,0.94);border:1px solid rgba(255,255,255,0.78);border-left:5px solid {border};border-radius:14px;padding:14px 15px;margin-top:14px;box-shadow:0 12px 25px rgba(15,47,116,0.18);">
        <div style="display:flex;align-items:center;gap:8px;margin-bottom:7px;">
            <span style="font-size:16px;">{icon}</span>
            <span style="font-size:12px;font-weight:800;color:#0F2F74;">{title}</span>
        </div>
        <div style="font-size:11px;color:#334155;line-height:1.75;">{desc}</div>
        <div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:11px;">
            <span style="font-size:10px;background:#DBEAFE;color:#1D4ED8;border:1px solid #93C5FD;border-radius:999px;padding:3px 8px;font-weight:700;">Pembina</span>
            <span style="font-size:10px;background:#FFF7ED;color:#D97706;border:1px solid #FDBA74;border-radius:999px;padding:3px 8px;font-weight:700;">Pengurus</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_sidebar_user_card(username, role_aktif):
    inisial = username[0].upper() if username else "?"
    role_label = (role_aktif or "pengguna").upper()
    role_color = "#1D4ED8" if role_aktif == "pembina" else "#D97706"
    st.markdown(f"""
    <div style="background:rgba(255,255,255,0.94);border:1px solid rgba(255,255,255,0.78);border-radius:14px;padding:14px;margin-top:12px;box-shadow:0 12px 25px rgba(15,47,116,0.18);">
        <div style="font-size:10px;color:#64748B;text-transform:uppercase;letter-spacing:1.4px;margin-bottom:10px;font-weight:800;">Akun Aktif</div>
        <div style="display:flex;align-items:center;gap:10px;">
            <div style="
                width:40px;height:40px;border-radius:13px;
                background:#DBEAFE;border:1.5px solid {role_color};
                display:flex;align-items:center;justify-content:center;
                font-size:14px;color:{role_color};font-weight:900;flex-shrink:0;
            ">{inisial}</div>
            <div style="min-width:0;">
                <div style="font-size:12px;color:#0F172A;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{username}</div>
                <div style="font-size:10px;color:{role_color};font-weight:900;text-transform:uppercase;margin-top:2px;">{role_label}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def close_sidebar_on_mobile():
    """Tutup sidebar otomatis SETELAH pengguna menekan menu navigasi, khusus di
    layar sempit (HP/tablet). Ini bukan API resmi Streamlit untuk mengontrol
    sidebar dari Python, jadi caranya 'meminjam' tombol collapse yang sudah ada
    lewat sedikit JavaScript. Kalau suatu saat Streamlit mengganti struktur
    HTML-nya, trik ini mungkin perlu disesuaikan lagi.
    """
    components.html(
        """
        <script>
        (function() {
            try {
                var doc = window.parent.document;
                var isMobile = window.parent.innerWidth < 768;
                if (!isMobile) { return; }

                var sidebar = doc.querySelector('section[data-testid="stSidebar"]');
                var isOpen = !sidebar || sidebar.getAttribute('aria-expanded') !== 'false';
                if (!isOpen) { return; }

                var btn = doc.querySelector('[data-testid="stSidebarCollapseButton"] button')
                    || doc.querySelector('[data-testid="stSidebarCollapsedControl"] button')
                    || doc.querySelector('[data-testid="collapsedControl"] button')
                    || doc.querySelector('[data-testid="collapsedControl"]');
                if (btn) { btn.click(); }
            } catch (e) { /* aman diabaikan, jangan sampai bikin app error */ }
        })();
        </script>
        """,
        height=0,
    )


def render_topbar(menu_name: str):
    # Aman untuk halaman publik: saat belum login, role/username bernilai None.
    role = (st.session_state.get('role') or 'PUBLIK').upper()
    username = st.session_state.get('username') or 'Tamu'
    role_color = "#2563EB" if role == "PEMBINA" else "#D97706"
    tahun_ajaran = get_tahun_ajaran()

    st.markdown(f"""
    <div style="
        background:rgba(255,255,255,0.88);
        border:1px solid #BFDBFE;
        border-left:4px solid #2563EB;
        border-radius:16px;
        padding:13px 16px;
        display:flex;
        align-items:center;
        justify-content:space-between;
        margin-bottom:18px;
        box-shadow:0 10px 28px rgba(30,64,175,0.09);
        backdrop-filter: blur(8px);
    ">
        <div style="display:flex;align-items:center;gap:9px;">
            <span style="font-size:16px;font-weight:800;color:#0F2F74;">{menu_name}</span>
            <span style="font-size:12px;color:#3B82F6;">· Tahun Ajaran {tahun_ajaran}</span>
        </div>
        <div style="display:flex;align-items:center;gap:10px;">
            <div style="
                font-size:11px;
                background:{role_color}14;
                color:{role_color};
                border:1px solid {role_color}45;
                border-radius:999px;
                padding:5px 12px;
                font-weight:800;
            ">🔐 {role} — {username}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_metric_card_custom(label: str, value: str, sub: str = "", accent: str = "#2563EB", icon: str = "📊"):
    st.markdown(f"""
    <div style="
        background:#FFFFFF;
        border:1px solid #BFDBFE;
        border-radius:10px;
        padding:16px 18px;
        position:relative;
        overflow:hidden;
        min-height:136px;
    ">
        <div style="position:absolute;top:0;left:0;right:0;height:2.5px;background:{accent};border-radius:2px 2px 0 0;"></div>
        <div style="font-size:11px;color:#1E293B;margin-bottom:10px;display:flex;align-items:center;gap:6px;font-weight:500;">
            <span style="font-size:13px;">{icon}</span> {label}
        </div>
        <div style="font-size:26px;font-weight:700;color:#D97706;line-height:1.2;max-width:78%;word-wrap:break-word;">{value}</div>
        <div style="font-size:11px;color:#475569;margin-top:8px;max-width:80%;line-height:1.5;">{sub}</div>
        <div style="
            position:absolute;right:16px;top:50%;transform:translateY(-50%);
            width:52px;height:52px;border-radius:14px;
            display:flex;align-items:center;justify-content:center;
            background:{accent}1f;border:1px solid {accent}55;
            box-shadow: inset 0 0 0 1px rgba(255,255,255,0.02);
            font-size:24px;
        ">{icon}</div>
    </div>
    """, unsafe_allow_html=True)


# ---------------------------------------------------------
# 3. KONEKSI DATABASE (MULTI-USER ISOLATION)
# ---------------------------------------------------------
def create_new_connection():
    return mysql.connector.connect(
        host=st.secrets["DB_HOST"],
        port=int(st.secrets["DB_PORT"]),
        user=st.secrets["DB_USER"],
        password=st.secrets["DB_PASS"],
        database=st.secrets["DB_NAME"],
        use_pure=True,
        autocommit=True  # Wajib agar data langsung tersimpan
    )


# 1. Simpan koneksi secara eksklusif untuk masing-masing user (Private Session)
if 'db_conn' not in st.session_state:
    st.session_state['db_conn'] = create_new_connection()

conn = st.session_state['db_conn']

# 2. Fitur Auto-Reconnect: Cek denyut nadi koneksi sebelum ngapa-ngapain
try:
    conn.ping(reconnect=True, attempts=3, delay=1)
except Exception:
    # Kalau terowongan diputus karena user kelamaan AFK, otomatis bikin baru!
    st.session_state['db_conn'] = create_new_connection()
    conn = st.session_state['db_conn']

# 3. Bikin kursor khusus untuk eksekusi query
cursor = conn.cursor(dictionary=True)


# ---------------------------------------------------------
# 4. SESSION STATE & LOGGING
# ---------------------------------------------------------
defaults = {
    'logged_in': False,
    'username': None,
    'role': None,
    'menu_aktif': "🏠 Dashboard",
    'menu_pilihan_key': "🏠 Dashboard",
    'login_attempts': 0,
    'lockout_until': 0,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


def catat_log(aksi):
    role_saat_ini = st.session_state['role'] if st.session_state['logged_in'] else 'anggota'
    waktu = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        cursor.execute(
            "INSERT INTO log_aktivitas (waktu, role, aksi) VALUES (%s, %s, %s)",
            (waktu, role_saat_ini, aksi)
        )
        conn.commit()
    except Exception:
        pass


def get_tahun_ajaran():
    """Menghasilkan tahun ajaran otomatis berdasarkan tanggal saat aplikasi dibuka.
    Logika umum Indonesia: tahun ajaran baru dimulai sekitar Juli.
    Contoh:
    - Januari 2026 -> 2025/2026
    - Juli 2026 -> 2026/2027
    """
    today = datetime.date.today()
    start_year = today.year if today.month >= 7 else today.year - 1
    return f"{start_year}/{start_year + 1}"


def proses_logout():
    catat_log("Keluar (logout) dari sistem")
    for k in ['logged_in', 'username', 'role']:
        st.session_state[k] = False if k == 'logged_in' else None
    st.session_state['menu_aktif'] = "🏠 Dashboard"
    st.session_state['menu_pilihan_key'] = "🏠 Dashboard"
    st.rerun()


@st.dialog("⚠️ Konfirmasi Logout")
def dialog_konfirmasi_logout():
    st.markdown("""
    <div style="text-align:center;padding:10px 0;">
        <div style="font-size:36px;margin-bottom:10px;">🚪</div>
        <p style="color:#475569;">Apakah Anda yakin ingin keluar dari sistem?</p>
    </div>
    """, unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        if st.button("Ya, Keluar", type="primary", use_container_width=True):
            proses_logout()
    with c2:
        if st.button("Batal", use_container_width=True):
            st.rerun()


# ---------------------------------------------------------
# 5. HALAMAN LOGIN
# ---------------------------------------------------------
def halaman_login():
    st.markdown("""
    <div style="text-align:center;margin:20px 0 10px;">
        <div style="font-size:48px;margin-bottom:10px;">🕌</div>
        <h2 style="color:#2563EB;font-size:22px;font-weight:600;margin-bottom:4px;">Portal Login ROHIS-MATCH</h2>
        <p style="color:#64748B;font-size:13px;">Sistem Pendukung Keputusan Divisi Rohis SMPN 87 Jakarta</p>
    </div>
    """, unsafe_allow_html=True)

    render_divider_arabic()

    col1, col2, col3 = st.columns([1, 1.6, 1])
    with col2:
        st.markdown("""
        <div style="
            background:#FFFFFF;
            border:1px solid #93C5FD;
            border-top:3px solid #2563EB;
            border-radius:12px;
            padding:24px;
        ">
            <div style="font-size:15px;font-weight:600;color:#2563EB;margin-bottom:16px;text-align:center;">
                👤 Masuk ke Sistem
            </div>
        </div>
        """, unsafe_allow_html=True)

        with st.form("form_login"):
            input_user = st.text_input("Username", placeholder="Masukkan username...")
            input_pass = st.text_input("Password", type="password", placeholder="Masukkan password...")
            btn_login = st.form_submit_button("🔐 Login", type="primary", use_container_width=True)

            if btn_login:
                if time.time() < st.session_state['lockout_until']:
                    sisa = int(st.session_state['lockout_until'] - time.time())
                    st.error(f"🛑 Sistem terkunci! Coba lagi dalam **{sisa} detik**.")
                    catat_log("Mencoba login saat masa penalti")
                else:
                    if not input_user or not input_pass:
                        st.warning("⚠️ Username dan Password tidak boleh kosong!")
                    else:
                        cursor.execute(
                            "SELECT * FROM user WHERE username = %s AND password = %s",
                            (input_user, input_pass)
                        )
                        user_data = cursor.fetchone()

                        if user_data:
                            st.session_state.update({
                                'login_attempts': 0,
                                'lockout_until': 0,
                                'logged_in': True,
                                'username': user_data['username'],
                                'role': user_data['role'],
                                'menu_aktif': "🏠 Dashboard",
                                'menu_pilihan_key': "🏠 Dashboard",
                            })
                            catat_log(f"Login berhasil: {user_data['username']}")
                            st.success("✅ Login berhasil! Memuat sistem...")
                            time.sleep(1)
                            st.rerun()
                        else:
                            st.session_state['login_attempts'] += 1
                            catat_log(f"Gagal login ke-{st.session_state['login_attempts']}: {input_user}")
                            if st.session_state['login_attempts'] >= 3:
                                st.session_state['lockout_until'] = time.time() + 30
                                st.error("⚠️ Terlalu banyak percobaan gagal! Sistem terkunci 30 detik.")
                            else:
                                sisa = 3 - st.session_state['login_attempts']
                                st.error(f"❌ Username atau Password salah! (Sisa kesempatan: **{sisa}**)")


# ---------------------------------------------------------
# 6. STATISTIK
# ---------------------------------------------------------
def get_statistik():
    cursor.execute("SELECT COUNT(kd_siswa) AS total FROM siswa")
    total_siswa = cursor.fetchone()['total']
    cursor.execute("SELECT COUNT(id_divisi) AS total FROM divisi")
    total_divisi = cursor.fetchone()['total']
    cursor.execute("SELECT COUNT(id_kriteria) AS total FROM kriteria")
    total_kriteria = cursor.fetchone()['total']
    cursor.execute("SELECT COUNT(DISTINCT kd_siswa) AS total FROM hasil_ranking")
    total_ranked = cursor.fetchone()['total']
    return total_siswa, total_divisi, total_kriteria, total_ranked


# ---------------------------------------------------------
# 7. HALAMAN DASHBOARD
# ---------------------------------------------------------
def halaman_dashboard():
    if st.session_state['logged_in']:
        render_topbar("🏠 Dashboard")

        role = st.session_state['role'].lower()
        nama = st.session_state['username']

        if role == 'pembina':
            greeting = f"Assalamu'alaikum, Bapak/Ibu {nama}"
            sub = "Selamat datang kembali di Sistem Pendukung Keputusan Divisi Rohis"
        else:
            greeting = f"Assalamu'alaikum, Kak {nama}"
            sub = "Selamat datang, Pengurus Rohis SMPN 87 Jakarta"

        render_page_header("🕌", greeting, sub)
    else:
        st.markdown("""
        <div style="text-align:center;padding:4px 0 8px;">
            <div style="font-size:36px;margin-bottom:6px;">🕌</div>
            <h1 style="color:#2563EB;font-size:24px;font-weight:600;margin:0 0 4px;">ROHIS-MATCH</h1>
            <p style="color:#64748B;font-size:13px;margin:0;">Sistem Pendukung Keputusan Penempatan Divisi</p>
        </div>
        """, unsafe_allow_html=True)

    render_divider_arabic()

    st.markdown("##### 📊 Ringkasan Data", unsafe_allow_html=True)
    total_siswa, total_divisi, total_kriteria, total_ranked = get_statistik()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_metric_card_custom("Total Anggota", f"{total_siswa}", "Siswa terdaftar", "#D97706", "👥")
    with c2:
        render_metric_card_custom("Total Divisi", f"{total_divisi}", "Divisi tersedia", "#D97706", "🏷️")
    with c3:
        render_metric_card_custom("Kriteria Penilaian", f"{total_kriteria}", "Aspek penilaian", "#D97706", "📋")
    with c4:
        pct = f"{(total_ranked/total_siswa*100):.0f}%" if total_siswa else "0%"
        render_metric_card_custom("Sudah Diranking", f"{total_ranked}", f"dari {total_siswa} siswa ({pct})", "#D97706", "⭐")

    render_divider_arabic()

    col_chart, col_rank = st.columns([2, 1], gap="medium")

    with col_chart:
        st.markdown('<div class="rm-section-title">📈 Sebaran Anggota per Divisi</div>', unsafe_allow_html=True)

        cursor.execute("""
            SELECT d.nama_divisi, COUNT(h.id_ranking) as jumlah
            FROM divisi d
            LEFT JOIN hasil_ranking h ON d.id_divisi = h.id_divisi
            GROUP BY d.id_divisi
        """)
        data_sebaran = cursor.fetchall()

        if data_sebaran:
            df_sebaran = pd.DataFrame(data_sebaran)
            df_sebaran = df_sebaran.rename(columns={'nama_divisi': 'Divisi', 'jumlah': 'Jumlah Siswa'})
            # Label sumbu dipersingkat (buang embel-embel "(Kesenian)") biar tidak numpuk
            # di layar sempit/HP. Nama lengkap tetap muncul di tooltip saat disentuh/hover.
            df_sebaran['Divisi Label'] = df_sebaran['Divisi'].str.replace(
                r"\s*\(Kesenian\)", "", regex=True
            )

            chart = alt.Chart(df_sebaran).mark_bar(
                color='#2563EB',
                cornerRadiusTopLeft=8,
                cornerRadiusTopRight=8,
                size=30
            ).encode(
                x=alt.X(
                    'Divisi Label:N',
                    sort=alt.EncodingSortField(field='Jumlah Siswa', order='descending'),
                    axis=alt.Axis(
                        labelAngle=-60,
                        title=None,
                        labelColor='#0F2F74',
                        labelFontSize=10,
                        labelLimit=70,
                        labelOverlap=False,
                        labelPadding=4
                    )
                ),
                y=alt.Y(
                    'Jumlah Siswa:Q',
                    axis=alt.Axis(
                        grid=True,
                        gridColor='#BFDBFE',
                        title=None,
                        labelColor='#0F2F74',
                        tickMinStep=1
                    )
                ),
                tooltip=[
                    alt.Tooltip('Divisi:N', title='Nama Divisi'),
                    alt.Tooltip('Jumlah Siswa:Q', title='Total Anggota')
                ]
            ).properties(
                height=360,
                background='#EAF3FF',
                padding={'left': 4, 'right': 4, 'top': 8, 'bottom': 60}
            ).configure_view(
                strokeWidth=0
            ).configure_axis(
                domainColor='#93C5FD',
                tickColor='#93C5FD'
            )

            st.altair_chart(chart, use_container_width=True)
        else:
            st.info("Belum ada data penempatan divisi.")

    with col_rank:
        cursor.execute("""
            SELECT s.nama_siswa, s.kelas,
                   COALESCE((
                       SELECT GROUP_CONCAT(d.nama_divisi SEPARATOR ' / ') 
                       FROM hasil_ranking h 
                       JOIN divisi d ON h.id_divisi = d.id_divisi 
                       WHERE h.kd_siswa = s.kd_siswa
                   ), 'Belum Ditentukan') as nama_divisi,
                   AVG(n.nilai_aktual) * 20 as rata_rata_100
            FROM siswa s
            JOIN nilai_siswa n ON s.kd_siswa = n.kd_siswa
            WHERE s.kd_siswa IN (SELECT kd_siswa FROM hasil_ranking)
            GROUP BY s.kd_siswa, s.nama_siswa, s.kelas
            HAVING COUNT(DISTINCT n.id_kriteria) = 5
            ORDER BY rata_rata_100 DESC
            LIMIT 5
        """)
        top_list = cursor.fetchall()

        medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"]

        html_parts = []
        html_parts.append('<div class="rm-top-panel">')
        html_parts.append('<div class="rm-top-title">🏆 Top 5 Anggota dengan Nilai Keseluruhan Terbaik</div>')

        if top_list:
            for i, siswa in enumerate(top_list):
                inisial = "".join([n[0].upper() for n in siswa["nama_siswa"].split()[:2]])
                skor_pct = float(siswa["rata_rata_100"])
                divisi = siswa["nama_divisi"].split(" / ")[0] if siswa["nama_divisi"] else "Belum Ditentukan"

                border_color = "#D97706" if i == 0 else "#93C5FD"
                text_color = "#D97706" if i == 0 else "#2563EB"
                item_class = "rm-top-item first" if i == 0 else "rm-top-item"

                html_parts.append(
                    f'<div class="{item_class}" style="border-color:{border_color};">'
                    f'<span style="font-size:14px;width:20px;flex-shrink:0;">{medals[i]}</span>'
                    f'<div style="'
                    f'width:30px;height:30px;border-radius:50%;'
                    f'background:#DBEAFE;border:1.5px solid {border_color};'
                    f'display:flex;align-items:center;justify-content:center;'
                    f'font-size:10px;color:{text_color};font-weight:800;flex-shrink:0;'
                    f'">{inisial}</div>'
                    f'<div style="flex:1;min-width:0;">'
                    f'<div style="font-size:11px;color:#1E293B;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-weight:700;">'
                    f'{siswa["nama_siswa"]}'
                    f'</div>'
                    f'<div style="font-size:10px;color:#64748B;margin-top:2px;">{divisi}</div>'
                    f'</div>'
                    f'<div style="font-size:12px;font-weight:900;color:{text_color};white-space:nowrap;">'
                    f'{skor_pct:.1f}/100'
                    f'</div>'
                    f'</div>'
                )
        else:
            html_parts.append(
                '<div style="'
                'background:#EFF6FF;'
                'border:1px dashed #93C5FD;'
                'border-radius:13px;'
                'padding:16px;'
                'color:#64748B;'
                'font-size:12px;'
                'line-height:1.6;'
                '">'
                'Belum ada data ranking yang dapat ditampilkan.'
                '</div>'
            )

        html_parts.append('</div>')

        st.markdown("".join(html_parts), unsafe_allow_html=True)

    # Log aktivitas terbaru (hanya jika login)
    if st.session_state['logged_in']:
        render_divider_arabic()
        st.markdown("##### 🕐 Aktivitas Terbaru", unsafe_allow_html=True)

        st.markdown("""
        <div style="
            background:rgba(255,255,255,0.84);
            border:1px solid #B7D3FF;
            border-left:5px solid #2563EB;
            border-radius:14px;
            padding:14px 16px;
            margin:8px 0 12px;
            box-shadow:0 8px 22px rgba(30,64,175,0.07);
        ">
            <div style="font-size:13px;font-weight:800;color:#0F2F74;margin-bottom:4px;">
                👀 Pantau Aktivitas Sistem
            </div>
            <div style="font-size:12px;color:#475569;line-height:1.65;">
                Lihat riwayat aktivitas terbaru pengguna yang mengakses dan menggunakan web ROHIS-MATCH.
                Catatan ini membantu Pembina dan Pengurus memantau penggunaan sistem secara lebih transparan.
            </div>
        </div>
        """, unsafe_allow_html=True)

        try:
            cursor.execute("SELECT waktu, role, aksi FROM log_aktivitas ORDER BY waktu DESC LIMIT 6")
            logs = cursor.fetchall()
            if logs:
                for log in logs:
                    color = "#2563EB" if "berhasil" in log['aksi'].lower() else "#D97706" if "simpan" in log['aksi'].lower() or "input" in log['aksi'].lower() else "#64748B"
                    st.markdown(f"""
                    <div style="
                        display:flex;
                        gap:12px;
                        align-items:flex-start;
                        padding:10px 0;
                        border-bottom:1px solid rgba(148,163,184,0.35);
                    ">
                        <div style="width:9px;height:9px;border-radius:50%;background:{color};margin-top:5px;flex-shrink:0;"></div>
                        <div style="flex:1;">
                            <div style="font-size:12px;color:#334155;">{log['aksi']}</div>
                            <div style="font-size:10px;color:#3B82F6;margin-top:3px;font-weight:600;">{log['waktu']} · {log['role'].upper()}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("Belum ada aktivitas terbaru yang tercatat.")
        except Exception:
            pass


# ---------------------------------------------------------
# 8. HALAMAN DATA SISWA (CRUD)
# ---------------------------------------------------------
def halaman_data_siswa():
    render_topbar("👥 Data Anggota")
    render_page_header("👥", "Manajemen Data Anggota", "Kelola data anggota Rohis yang akan diseleksi penempatan divisinya")

    list_kelas = ["7.1","7.2","7.3","7.4","7.5","7.6","8.1","8.2","8.3","8.4","8.5","8.6"]

    cursor.execute("SELECT kd_siswa, nama_siswa, kelas FROM siswa ORDER BY kd_siswa DESC")
    data_siswa = cursor.fetchall()

    st.markdown("""
    <div style="background:#FFFFFF;border:1px solid #BFDBFE;border-radius:10px;padding:16px;margin-bottom:12px;">
        <div style="font-size:13px;font-weight:500;color:#2563EB;margin-bottom:10px;">📋 Daftar Anggota Terdaftar</div>
    """, unsafe_allow_html=True)

    if data_siswa:
            df_siswa = pd.DataFrame(data_siswa)
            df_siswa.columns = ['ID Siswa', 'Nama Lengkap', 'Kelas']

            # Bikin salinan khusus untuk UI: Tambah kolom 'No.' berurutan & hilangkan 'ID Siswa'
            df_tampil = df_siswa.copy()
            df_tampil.insert(0, 'No.', range(1, len(df_tampil) + 1))
            df_tampil = df_tampil[['No.', 'Nama Lengkap', 'Kelas']]

            # Tampilkan df_tampil, tapi biarkan df_siswa utuh untuk fitur Edit & Hapus di bawahnya
            st.dataframe(df_tampil, use_container_width=True, hide_index=True)
    else:
            st.info("Belum ada data anggota yang terdaftar.")
            df_siswa = pd.DataFrame()

    st.markdown("</div>", unsafe_allow_html=True)

    render_divider_arabic()
    tab_tambah, tab_edit, tab_hapus = st.tabs(["➕ Tambah Data", "✏️ Edit Data", "🗑️ Hapus Data"])

    with tab_tambah:
        with st.form("form_tambah_siswa"):
            st.markdown("<div style='font-size:14px;font-weight:500;color:#2563EB;margin-bottom:10px;'>Masukkan Data Anggota Baru</div>", unsafe_allow_html=True)
            input_nama = st.text_input("Nama Lengkap Siswa", placeholder="Contoh: Ahmad Fauzan")
            input_kelas = st.selectbox("Kelas", list_kelas)
            btn = st.form_submit_button("💾 Simpan ke Database", type="primary")
            if btn:
                if not input_nama.strip():
                    st.error("❌ Nama siswa tidak boleh kosong!")
                else:
                    try:
                        cursor.execute("INSERT INTO siswa (nama_siswa, kelas) VALUES (%s, %s)", (input_nama, input_kelas))
                        conn.commit()
                        catat_log(f"Menambahkan data siswa: {input_nama} ({input_kelas})")
                        st.success(f"✅ Data **{input_nama}** berhasil ditambahkan!")
                        time.sleep(1)
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")

    with tab_edit:
        if not df_siswa.empty:
            # Bikin kamus rahasia (ID -> Nama)
            map_siswa = dict(zip(df_siswa['ID Siswa'], df_siswa['Nama Lengkap']))

            # Jurus format_func biar ID gaib
            kd = st.selectbox(
                "Pilih Anggota yang akan diedit:",
                options=list(map_siswa.keys()),
                format_func=lambda x: map_siswa[x]
            )

            cursor.execute("SELECT * FROM siswa WHERE kd_siswa = %s", (kd,))
            lama = cursor.fetchone()
            with st.form("form_edit_siswa"):
                edit_nama = st.text_input("Nama Lengkap", value=lama['nama_siswa'])
                try:
                    idx = list_kelas.index(lama['kelas'])
                except ValueError:
                    idx = 0
                edit_kelas = st.selectbox("Kelas", list_kelas, index=idx)
                if st.form_submit_button("✏️ Update Data", type="primary"):
                    if not edit_nama.strip():
                        st.error("❌ Nama tidak boleh kosong!")
                    else:
                        cursor.execute("UPDATE siswa SET nama_siswa=%s, kelas=%s WHERE kd_siswa=%s", (edit_nama, edit_kelas, kd))
                        conn.commit()
                        catat_log(f"Mengubah data siswa ID {kd} → {edit_nama} ({edit_kelas})")
                        st.success("✅ Data berhasil diperbarui!")
                        time.sleep(1)
                        st.rerun()
        else:
            st.warning("Tidak ada data yang bisa diedit.")

    with tab_hapus:
        if not df_siswa.empty:
            # Bikin kamus rahasia (ID -> Nama)
            map_siswa = dict(zip(df_siswa['ID Siswa'], df_siswa['Nama Lengkap']))

            # Jurus format_func biar ID gaib
            kd = st.selectbox(
                "Pilih Anggota yang akan dihapus:",
                options=list(map_siswa.keys()),
                format_func=lambda x: map_siswa[x]
            )

            nama_hapus = map_siswa[kd]  # Ambil nama langsung dari kamus

            st.markdown(f"""
            <div style="background:#FEF2F2;border:1px solid #FECACA;border-left:4px solid #EF4444;
                        border-radius:8px;padding:12px 16px;margin-bottom:12px;">
                <div style="font-size:13px;color:#B91C1C;font-weight:500;">⚠️ Peringatan</div>
                <div style="font-size:12px;color:#475569;margin-top:4px;">
                    Menghapus <strong style="color:#B91C1C;">{nama_hapus}</strong> juga akan menghapus seluruh data nilainya. Tindakan ini tidak dapat dibatalkan.
                </div>
            </div>
            """, unsafe_allow_html=True)
            with st.form("form_hapus_siswa"):
                if st.form_submit_button("🗑️ Ya, Hapus Permanen", type="primary"):
                    cursor.execute("DELETE FROM siswa WHERE kd_siswa = %s", (kd,))
                    conn.commit()
                    catat_log(f"Menghapus siswa: {nama_hapus}")
                    st.success("✅ Data berhasil dihapus.")
                    time.sleep(1)
                    st.rerun()
        else:
            st.warning("Tidak ada data yang bisa dihapus.")


# ---------------------------------------------------------
# 9. HALAMAN PENGATURAN AKUN
# ---------------------------------------------------------
def halaman_profil():
    render_topbar("⚙️ Pengaturan Akun")
    render_page_header("⚙️", "Pengaturan Akun", "Kelola kredensial akun Anda untuk menjaga keamanan sistem")

    uname = st.session_state['username']
    cursor.execute("SELECT * FROM user WHERE username = %s", (uname,))
    user_info = cursor.fetchone()

    if not user_info:
        st.error("Gagal memuat data akun dari database.")
        return

    tab_info, tab_user, tab_pass = st.tabs(["ℹ️ Info Akun", "✏️ Ubah Username", "🔒 Ubah Password"])

    with tab_info:
        st.markdown(f"""
        <div style="background:#FFFFFF;border:1px solid #BFDBFE;border-radius:10px;padding:20px;max-width:480px;">
            <div style="display:flex;align-items:center;gap:14px;margin-bottom:16px;">
                <div style="
                    width:52px;height:52px;border-radius:50%;
                    background:#DBEAFE;border:2px solid #2563EB;
                    display:flex;align-items:center;justify-content:center;
                    font-size:20px;color:#2563EB;font-weight:700;
                ">{user_info['username'][0].upper()}</div>
                <div>
                    <div style="font-size:16px;font-weight:600;color:#102A43;">{user_info['username']}</div>
                    <div style="
                        font-size:11px;margin-top:4px;padding:2px 10px;
                        background:#DBEAFE;color:#2563EB;border:1px solid #3B82F6;
                        border-radius:20px;display:inline-block;font-weight:500;
                    ">{user_info['role'].upper()}</div>
                </div>
            </div>
            <div style="border-top:1px solid #BFDBFE;padding-top:14px;">
                <div style="font-size:12px;color:#64748B;margin-bottom:6px;">Hak akses Anda menentukan batasan manipulasi data kriteria dan perhitungan algoritma SPK.</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with tab_user:
        with st.form("form_ubah_username"):
            st.markdown("<div style='font-size:14px;font-weight:500;color:#2563EB;margin-bottom:10px;'>Ganti Username Akun</div>", unsafe_allow_html=True)
            new_user = st.text_input("Username Baru")
            if st.form_submit_button("🔄 Perbarui Username", type="primary"):
                if not new_user.strip():
                    st.error("❌ Username baru tidak boleh kosong!")
                elif new_user == uname:
                    st.warning("Username baru sama dengan yang sekarang.")
                else:
                    cursor.execute("SELECT * FROM user WHERE username = %s", (new_user,))
                    if cursor.fetchone():
                        st.error("🛑 Username sudah dipakai akun lain!")
                    else:
                        try:
                            cursor.execute("UPDATE user SET username=%s WHERE username=%s", (new_user, uname))
                            conn.commit()
                            catat_log(f"Mengubah username → {new_user}")
                            st.session_state['username'] = new_user
                            st.success("✅ Username berhasil diubah!")
                            time.sleep(1)
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {e}")

    with tab_pass:
        with st.form("form_ubah_password"):
            st.markdown("<div style='font-size:14px;font-weight:500;color:#2563EB;margin-bottom:10px;'>Ganti Kata Sandi</div>", unsafe_allow_html=True)
            old_p = st.text_input("Password Lama", type="password")
            new_p = st.text_input("Password Baru", type="password")
            conf_p = st.text_input("Konfirmasi Password Baru", type="password")
            if st.form_submit_button("🔒 Perbarui Password", type="primary"):
                if old_p != user_info['password']:
                    st.error("❌ Password lama salah!")
                elif not new_p.strip():
                    st.error("❌ Password baru tidak boleh kosong!")
                elif new_p != conf_p:
                    st.error("❌ Konfirmasi password tidak cocok!")
                else:
                    try:
                        cursor.execute("UPDATE user SET password=%s WHERE username=%s", (new_p, uname))
                        conn.commit()
                        catat_log("Mengubah kata sandi akun")
                        st.success("🔒 Password berhasil diperbarui!")
                    except Exception as e:
                        st.error(f"Error: {e}")


# ---------------------------------------------------------
# 10. HALAMAN INPUT PENILAIAN
# ---------------------------------------------------------
def halaman_input_nilai():
    render_topbar("📝 Input Penilaian")
    render_page_header("📝", "Input Penilaian Aktual Siswa", "Modul Core Engine: Menginput nilai tes untuk diproses pada algoritma Profile Matching")

    cursor.execute("SELECT kd_siswa, nama_siswa FROM siswa ORDER BY nama_siswa ASC")
    data_siswa = cursor.fetchall()
    cursor.execute("SELECT id_kriteria, nama_kriteria FROM kriteria")
    data_kriteria = cursor.fetchall()

    if not data_siswa or not data_kriteria:
        st.warning("⚠️ Data Master belum lengkap. Lengkapi Data Anggota dan Kriteria terlebih dahulu.")
        return

    # Buat dictionary pemetaan ID ke Nama Siswa
    map_siswa = {s['kd_siswa']: s['nama_siswa'] for s in data_siswa}

    # Gunakan format_func untuk menyembunyikan ID di layar (tampil nama doang)
    kd_terpilih = st.selectbox(
        "🎓 Pilih Siswa yang Dinilai:",
        options=list(map_siswa.keys()),
        format_func=lambda x: map_siswa[x]
    )

    pilihan_skala = [
        "1 - Sangat Kurang",
        "2 - Kurang",
        "3 - Cukup / Standar",
        "4 - Baik",
        "5 - Sangat Baik"
    ]

    # Tampilkan nilai lama jika ada
    cursor.execute("SELECT id_kriteria, nilai_aktual FROM nilai_siswa WHERE kd_siswa = %s", (kd_terpilih,))
    nilai_lama = {n['id_kriteria']: n['nilai_aktual'] for n in cursor.fetchall()}

    render_divider_arabic()
    st.markdown("""
    <div style="background:#FFFFFF;border:1px solid #BFDBFE;border-radius:10px;padding:16px;margin-bottom:12px;">
        <div style="font-size:13px;font-weight:500;color:#2563EB;margin-bottom:4px;">📊 Skala Penilaian</div>
        <div style="font-size:11px;color:#64748B;">1 = Sangat Kurang · 2 = Kurang · 3 = Cukup · 4 = Baik · 5 = Sangat Baik</div>
    </div>
    """, unsafe_allow_html=True)

    with st.form("form_input_nilai"):
        nilai_inputan = {}
        c1, c2 = st.columns(2)
        for i, k in enumerate(data_kriteria):
            default_idx = (nilai_lama.get(k['id_kriteria'], 3) - 1)
            with c1 if i % 2 == 0 else c2:
                nilai_inputan[k['id_kriteria']] = st.selectbox(
                    f"📌 {k['nama_kriteria']}",
                    options=pilihan_skala,
                    index=default_idx,
                )
        st.markdown("<br>", unsafe_allow_html=True)
        if st.form_submit_button("💾 Simpan Nilai ke Database", type="primary"):
            try:
                cursor.execute("DELETE FROM nilai_siswa WHERE kd_siswa = %s", (kd_terpilih,))
                for id_k, val_str in nilai_inputan.items():
                    angka = int(val_str.split(" - ")[0])
                    cursor.execute(
                        "INSERT INTO nilai_siswa (kd_siswa, id_kriteria, nilai_aktual) VALUES (%s, %s, %s)",
                        (kd_terpilih, id_k, angka)
                    )
                conn.commit()
                catat_log(f"Input/Update nilai siswa ID: {kd_terpilih}")
                st.success("✅ Nilai aktual siswa berhasil disimpan!")
            except Exception as e:
                st.error(f"Kesalahan: {e}")


# ---------------------------------------------------------
# 11. HALAMAN HASIL SPK (PROFILE MATCHING + OPTIMASI BILP)
# ---------------------------------------------------------
def bobot_gap(gap):
    mapping = {
        0: 5.0, 1: 4.5, -1: 4.0, 2: 3.5, -2: 3.0,
        3: 2.5, -3: 2.0, 4: 1.5, -4: 1.0, 5: 0.5, -5: 0.0
    }
    return mapping.get(gap, 0.0)


def bobot_gap_minimum(gap):
    """Skema GAP Ambang Minimum: kelebihan kompetensi (GAP >= 0) mendapat bobot maksimum 5.0."""
    if gap >= 0:
        return 5.0
    return bobot_gap(gap)


def halaman_hasil_spk():
    render_topbar("⭐ Hasil Ranking")
    render_page_header("⭐", "Hasil Ranking Profile Matching", "Rekomendasi penempatan divisi berdasarkan algoritma Profile Matching")

    role_aktif = st.session_state['role'].lower() if st.session_state['logged_in'] else 'publik'

    st.markdown("""
    <div style="background:#FFFFFF;border:1px solid #BFDBFE;border-left:4px solid #D97706;border-radius:10px;padding:14px 16px;margin-bottom:14px;">
        <div style="font-size:13px;font-weight:600;color:#D97706;margin-bottom:6px;">📘 Cara Membaca Hasil Rekomendasi</div>
        <div style="font-size:12px;color:#475569;line-height:1.7;">
            Sistem mencocokkan nilai setiap siswa dengan kebutuhan ideal tiap divisi Rohis. Hasil dengan skor tertinggi
            menjadi rekomendasi utama. Istilah <strong>Nilai Kekuatan Utama (NCF)</strong> berarti nilai pada aspek yang paling penting,
            sedangkan <strong>Nilai Pendukung (NSF)</strong> adalah nilai pada aspek pendukung tambahan.
        </div>
    </div>
    """, unsafe_allow_html=True)

    TARGET_DIVISI = {
        "Syiar":              {"K1": 3, "K2": 3, "K3": 4, "K4": 3, "K5": 4},
        "Tilawah (Kesenian)": {"K1": 4, "K2": 4, "K3": 3, "K4": 3, "K5": 4},
        "Da'i (Kesenian)":    {"K1": 3, "K2": 4, "K3": 4, "K4": 3, "K5": 4},
        "Seni/Kaligrafi":     {"K1": 3, "K2": 3, "K3": 3, "K4": 4, "K5": 4},
        "PSDM":               {"K1": 4, "K2": 4, "K3": 4, "K4": 3, "K5": 4},
        "Sosial":             {"K1": 3, "K2": 3, "K3": 4, "K4": 3, "K5": 4},
        "Takmir Musholla":    {"K1": 4, "K2": 4, "K3": 4, "K4": 3, "K5": 4},
        "CCI (Kesenian)":     {"K1": 4, "K2": 4, "K3": 4, "K4": 3, "K5": 4},
        "Tahfidz (Kesenian)": {"K1": 4, "K2": 4, "K3": 3, "K4": 3, "K5": 4},
    }

    # Core Factor ditentukan berdasarkan validasi mitra, bukan berdasarkan angka target >= 4.
    CORE_FACTOR_DIVISI = {
        "Syiar":              ["K3", "K5"],
        "Tilawah (Kesenian)": ["K1", "K2", "K5"],
        "Da'i (Kesenian)":    ["K2", "K3", "K5"],
        "Seni/Kaligrafi":     ["K4", "K5"],
        "PSDM":               ["K3", "K5"],
        "Sosial":             ["K3", "K5"],
        "Takmir Musholla":    ["K1", "K2", "K5"],
        "CCI (Kesenian)":     ["K1", "K2", "K5"],
        "Tahfidz (Kesenian)": ["K1", "K2", "K5"],
    }

    K_LIST = ["K1", "K2", "K3", "K4", "K5"]

    DIVISI_IDS = {
        "Syiar": 1, "Tilawah (Kesenian)": 2, "Da'i (Kesenian)": 3,
        "Seni/Kaligrafi": 4, "PSDM": 5, "Sosial": 6,
        "Takmir Musholla": 7, "CCI (Kesenian)": 8, "Tahfidz (Kesenian)": 9
    }

    def hitung_detail_divisi(na, div_name):
        target = TARGET_DIVISI.get(div_name)
        core_list = CORE_FACTOR_DIVISI.get(div_name, [])

        if not target or not core_list:
            return {
                "Asli Keseluruhan": 0.0,
                "Asli Syarat Utama": 0.0,
                "NCF": 0.0,
                "NSF": 0.0,
                "Skor Akhir": 0.0,
                "Kecocokan Divisi": 0.0,
            }

        secondary_list = [k for k in K_LIST if k not in core_list]

        bobot = {}
        for k in K_LIST:
            gap = int(na[k]) - int(target[k])
            bobot[k] = bobot_gap(gap)

        ncf = sum(bobot[k] for k in core_list) / len(core_list)
        nsf = sum(bobot[k] for k in secondary_list) / len(secondary_list) if secondary_list else 0.0
        skor_akhir = (0.6 * ncf) + (0.4 * nsf)

        asli_keseluruhan = (sum(int(na[k]) for k in K_LIST) / 25.0) * 100
        asli_syarat_utama = (sum(int(na[k]) for k in core_list) / (len(core_list) * 5.0)) * 100

        return {
            "Asli Keseluruhan": asli_keseluruhan,
            "Asli Syarat Utama": asli_syarat_utama,
            "NCF": ncf,
            "NSF": nsf,
            "Skor Akhir": skor_akhir,
            "Kecocokan Divisi": (skor_akhir / 5.0) * 100,
        }

    def get_data_klasemen():
        cursor.execute("""
            SELECT h.kd_siswa, s.nama_siswa, s.kelas,
                   MAX(h.skor_akhir) AS skor_akhir,
                   GROUP_CONCAT(d.nama_divisi SEPARATOR ' / ') AS nama_divisi
            FROM hasil_ranking h
            JOIN siswa s ON h.kd_siswa = s.kd_siswa
            JOIN divisi d ON h.id_divisi = d.id_divisi
            GROUP BY h.kd_siswa, s.nama_siswa, s.kelas
        """)
        hasil_db = cursor.fetchall()

        if not hasil_db:
            return []

        data = []

        for row in hasil_db:
            cursor.execute("""
                SELECT id_kriteria, nilai_aktual
                FROM nilai_siswa
                WHERE kd_siswa = %s
            """, (row['kd_siswa'],))
            marks = cursor.fetchall()

            na = {f"K{m['id_kriteria']}": int(m['nilai_aktual']) for m in marks}

            if len(na) != 5:
                continue

            detail_semua_divisi = {}
            for div in TARGET_DIVISI.keys():
                detail_semua_divisi[div] = hitung_detail_divisi(na, div)

            rekomendasi_text = row['nama_divisi'] if row['nama_divisi'] else "Belum Ditentukan"
            divisi_utama = rekomendasi_text.split(" / ")[0]
            detail_utama = detail_semua_divisi.get(divisi_utama, {})

            skor_float = float(row['skor_akhir']) if row['skor_akhir'] is not None else detail_utama.get("Skor Akhir", 0.0)
            persen = (skor_float / 5.0) * 100

            data.append({
                "Kd Siswa": row['kd_siswa'],
                "Nama Siswa": row['nama_siswa'],
                "Kelas": row['kelas'],
                "Asli Keseluruhan": detail_utama.get("Asli Keseluruhan", 0.0),
                "Detail Divisi": detail_semua_divisi,
                "NCF": detail_utama.get("NCF", 0.0),
                "NSF": detail_utama.get("NSF", 0.0),
                "Skor (%)": persen,
                "Rekomendasi": rekomendasi_text,
            })

        data.sort(
            key=lambda x: (x["Skor (%)"], x["NCF"], x["Asli Keseluruhan"]),
            reverse=True
        )

        return data

    def render_tabel_klasemen():
        data_mentah = get_data_klasemen()
        if not data_mentah:
            st.info("Belum ada data hasil perankingan di database.")
            return

        tab_individu, tab_keseluruhan = st.tabs(["👤 Cek Hasil Individu", "📊 Data Keseluruhan"])

        with tab_individu:
            render_divider_arabic()
            st.markdown("<div style='font-size:13px;color:#475569;margin-bottom:10px;'>🔍 Cari namamu untuk melihat detail rekomendasi divisi yang paling cocok.</div>", unsafe_allow_html=True)

            opsi = [f"{d['Nama Siswa']} (Kelas {d['Kelas']})" for d in data_mentah]
            pilih = st.selectbox("Nama Siswa:", opsi, index=None, placeholder="Ketik atau pilih nama...")

            if pilih:
                d = next(x for x in data_mentah if f"{x['Nama Siswa']} (Kelas {x['Kelas']})" == pilih)
                divisi_utama = d['Rekomendasi'].split(" / ")[0]

                st.markdown(f"""
                <div style="
                    background:linear-gradient(135deg,#FFFFFF,#DBEAFE);
                    border:1px solid #93C5FD;border-top:3px solid #2563EB;
                    border-radius:12px;padding:20px;margin:12px 0;
                ">
                    <div style="font-size:20px;margin-bottom:4px;">🎉</div>
                    <div style="font-size:17px;font-weight:600;color:#2563EB;margin-bottom:4px;">
                        Selamat, {d['Nama Siswa']}!
                    </div>
                    <div style="font-size:12px;color:#64748B;">Kelas {d['Kelas']}</div>
                </div>
                """, unsafe_allow_html=True)

                c1, c2, c3 = st.columns(3)
                with c1:
                    render_metric_card_custom("Rekomendasi Divisi", divisi_utama, "", "#2563EB", "🏷️")
                with c2:
                    render_metric_card_custom("Tingkat Kecocokan", f"{d['Skor (%)']:.2f}%", "Seberapa cocok nilai siswa dengan kebutuhan divisi", "#D97706", "📊")
                with c3:
                    render_metric_card_custom("Kelayakan Karakter", f"{d['NCF']:.2f} / 5.0", "Kesesuaian sifat dengan kriteria wajib divisi ini", "#3B82F6", "⭐")

                st.markdown(f"""
                <div style="background:#FFFFFF;border:1px solid #BFDBFE;border-radius:10px;padding:16px;margin-top:12px;">
                    <div style="font-size:13px;font-weight:500;color:#2563EB;margin-bottom:8px;">💡 Alasan Rekomendasi</div>
                    <div style="font-size:12px;color:#475569;line-height:1.7;">
                        Sistem membandingkan nilai siswa dengan kebutuhan ideal setiap divisi. Hasil terbaikmu ada pada
                        divisi <strong style="color:#D97706">{divisi_utama}</strong> karena nilai yang kamu miliki paling mendekati
                        kebutuhan divisi tersebut. Tingkat kecocokanmu mencapai
                        <strong style="color:#2563EB">{d['Skor (%)']:.2f}%</strong>, artinya potensi dan kemampuanmu dinilai paling sesuai
                        untuk berkontribusi di divisi ini. Semakin kecil selisih nilai dengan kebutuhan divisi,
                        semakin tinggi rekomendasi yang diberikan sistem.
                    </div>
                </div>
                """, unsafe_allow_html=True)

        with tab_keseluruhan:
            if 'filter_divisi' not in st.session_state:
                st.session_state['filter_divisi'] = "Semua Divisi"

            list_divisi = ["Semua Divisi","Syiar","Tilawah (Kesenian)","Da'i (Kesenian)",
                           "Seni/Kaligrafi","PSDM","Sosial","Takmir Musholla","CCI (Kesenian)","Tahfidz (Kesenian)"]

            st.markdown("<div style='font-size:13px;color:#475569;margin-bottom:8px;'>🔍 Filter Divisi:</div>", unsafe_allow_html=True)
            for i in range(0, len(list_divisi), 5):
                cols = st.columns(5)
                for j in range(5):
                    if i + j < len(list_divisi):
                        div = list_divisi[i + j]
                        with cols[j]:
                            btn_type = "primary" if st.session_state['filter_divisi'] == div else "secondary"
                            if st.button(div, type=btn_type, use_container_width=True, key=f"btn_f_{i+j}"):
                                st.session_state['filter_divisi'] = div
                                st.rerun()

            render_divider_arabic()

            filter_aktif = st.session_state['filter_divisi']

            if filter_aktif == "Semua Divisi":
                data_fil = data_mentah.copy()
                data_fil.sort(
                    key=lambda x: (x["Skor (%)"], x["NCF"], x["Asli Keseluruhan"]),
                    reverse=True
                )
            else:
                # JURUS SULAP: Filter dulu siswanya, buang yang rekomendasinya nggak cocok!
                data_fil = [d for d in data_mentah if filter_aktif in d['Rekomendasi']]

                # Setelah difilter, baru di-sort (urutkan) berdasarkan nilai tertingginya
                data_fil.sort(
                    key=lambda x: (
                        x["Detail Divisi"].get(filter_aktif, {}).get("Asli Syarat Utama", 0.0),
                        x["Detail Divisi"].get(filter_aktif, {}).get("NCF", 0.0),
                        x["Detail Divisi"].get(filter_aktif, {}).get("Kecocokan Divisi", 0.0),
                    ),
                    reverse=True
                )

            klasemen = []

            for idx, d in enumerate(data_fil):
                if filter_aktif == "Semua Divisi":
                    row_data = {
                        "Rank": idx + 1,
                        "Nama Siswa": d["Nama Siswa"],
                        "Kelas": d["Kelas"],
                        "Nilai Tes Keseluruhan (Max 100)": f"{d['Asli Keseluruhan']:.1f}",
                        "Kelayakan Karakter (Max 5.0)": f"{d['NCF']:.2f}",
                        "Persentase Kecocokan (Max 100%)": f"{d['Skor (%)']:.2f}%",
                        "Rekomendasi": d["Rekomendasi"],
                    }
                else:
                    detail_fokus = d["Detail Divisi"].get(filter_aktif, {})

                    row_data = {
                        "Rank": idx + 1,
                        "Nama Siswa": d["Nama Siswa"],
                        "Kelas": d["Kelas"],
                        "Nilai Tes Keseluruhan (Max 100)": f"{detail_fokus.get('Asli Keseluruhan', 0.0):.1f}",
                        "Nilai Tes Khusus Divisi Ini (Max 100)": f"{detail_fokus.get('Asli Syarat Utama', 0.0):.1f}",
                        "Kelayakan Karakter (Max 5.0)": f"{detail_fokus.get('NCF', 0.0):.2f}",
                        "Persentase Kecocokan (Max 100%)": f"{detail_fokus.get('Kecocokan Divisi', 0.0):.2f}%",
                        "Fokus Divisi": filter_aktif,
                        "Rekomendasi Utama": d["Rekomendasi"],
                    }

                klasemen.append(row_data)

            if klasemen:
                df_klas = pd.DataFrame(klasemen)

                # Cek apakah user sedang login (Pembina/Pengurus)
                if st.session_state.get('logged_in'):
                    c_head, c_pdf, c_xls = st.columns([2, 1, 1])
                    with c_head:
                        st.markdown("### 🏆 Tabel Rekomendasi", unsafe_allow_html=True)

                        if st.session_state['filter_divisi'] == "Semua Divisi":
                            st.caption("Tabel menampilkan ranking rekomendasi utama berdasarkan hasil Profile Matching.")
                        else:
                            st.caption(f"Tabel menampilkan ranking talenta untuk divisi {st.session_state['filter_divisi']} berdasarkan nilai asli syarat utama, NCF, dan kecocokan divisi.")

                    buf = io.BytesIO()
                    with pd.ExcelWriter(buf, engine='openpyxl') as w:
                        df_klas.to_excel(w, index=False, sheet_name='Klasemen ROHIS')
                    with c_xls:
                        st.download_button("📊 Download Excel", data=buf.getvalue(),
                                           file_name=f"Laporan_Rohis_{datetime.date.today()}.xlsx",
                                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                           use_container_width=True, type="primary")
                    try:
                        from fpdf import FPDF
                        import tempfile, os

                        class PDF(FPDF):
                            def header(self):
                                self.set_font('Arial','B',12)
                                self.cell(0,10,'Laporan Hasil Penempatan Divisi ROHIS SMPN 87 Jakarta',0,1,'C')
                                if st.session_state['filter_divisi'] != "Semua Divisi":
                                    self.set_font('Arial','I',10)
                                    self.cell(0,8,f"Kategori: {st.session_state['filter_divisi']}",0,1,'C')
                                self.ln(5)

                        # JURUS SULAP: Ubah kertas ke Landscape ('L')
                        pdf = PDF('L', 'mm', 'A4')
                        pdf.add_page()

                        filter_aktif = st.session_state['filter_divisi']

                        if filter_aktif == "Semua Divisi":
                            # PDF Format 7 Kolom (Kertas Landscape luasnya ~277mm)
                            headers = ["Rank", "Nama Siswa", "Kls", "Tes Umum (100)", "Kelayakan (5)", "Kecocokan(%)", "Rekomendasi"]
                            widths  = [12, 55, 12, 30, 25, 25, 118]  # Total Pas 277mm

                            pdf.set_font("Arial", 'B', 9)
                            for h, w in zip(headers, widths):
                                pdf.cell(w, 10, h, 1, 0, 'C')
                            pdf.ln()

                            pdf.set_font("Arial", size=9)
                            for _, row in df_klas.iterrows():
                                pdf.cell(widths[0], 8, str(row['Rank']), 1, 0, 'C')
                                pdf.cell(widths[1], 8, str(row['Nama Siswa'])[:30], 1, 0, 'L')
                                pdf.cell(widths[2], 8, str(row['Kelas']), 1, 0, 'C')
                                pdf.cell(widths[3], 8, str(row['Nilai Tes Keseluruhan (Max 100)']), 1, 0, 'C')
                                pdf.cell(widths[4], 8, str(row['Kelayakan Karakter (Max 5.0)']), 1, 0, 'C')
                                pdf.cell(widths[5], 8, str(row['Persentase Kecocokan (Max 100%)']), 1, 0, 'C')

                                rek = str(row['Rekomendasi'])
                                if len(rek) > 75:
                                    rek = rek[:72] + "..."
                                pdf.cell(widths[6], 8, rek, 1, 0, 'L')
                                pdf.ln()

                        else:
                            # PDF Format 8 Kolom (Kertas Landscape ~277mm)
                            headers = ["Rank", "Nama Siswa", "Kls", "Umum(100)", "Khusus(100)", "Karakter(5)", "Cocok(%)", "Fokus Divisi"]
                            widths  = [10, 48, 10, 23, 23, 22, 22, 119]  # Total Pas 277mm

                            pdf.set_font("Arial", 'B', 9)
                            for h, w in zip(headers, widths):
                                pdf.cell(w, 10, h, 1, 0, 'C')
                            pdf.ln()

                            pdf.set_font("Arial", size=9)
                            for _, row in df_klas.iterrows():
                                pdf.cell(widths[0], 8, str(row['Rank']), 1, 0, 'C')
                                pdf.cell(widths[1], 8, str(row['Nama Siswa'])[:25], 1, 0, 'L')
                                pdf.cell(widths[2], 8, str(row['Kelas']), 1, 0, 'C')
                                pdf.cell(widths[3], 8, str(row['Nilai Tes Keseluruhan (Max 100)']), 1, 0, 'C')
                                pdf.cell(widths[4], 8, str(row['Nilai Tes Khusus Divisi Ini (Max 100)']), 1, 0, 'C')
                                pdf.cell(widths[5], 8, str(row['Kelayakan Karakter (Max 5.0)']), 1, 0, 'C')
                                pdf.cell(widths[6], 8, str(row['Persentase Kecocokan (Max 100%)']), 1, 0, 'C')

                                fokus = str(row['Fokus Divisi'])
                                if len(fokus) > 70:
                                    fokus = fokus[:67] + "..."
                                pdf.cell(widths[7], 8, fokus, 1, 0, 'L')
                                pdf.ln()

                        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                            pdf.output(tmp.name)
                            with open(tmp.name, "rb") as f:
                                pdf_bytes = f.read()
                        os.remove(tmp.name)

                        with c_pdf:
                            st.download_button("📄 Download PDF", data=pdf_bytes,
                                               file_name=f"Laporan_Rohis_{datetime.date.today()}.pdf",
                                               mime="application/pdf",
                                               use_container_width=True, type="primary")
                    except ImportError:
                        with c_pdf:
                            st.error("Install fpdf: pip install fpdf")
                else:
                    # Tampilan khusus Tamu Publik (Tanpa tombol Export)
                    st.markdown("### 🏆 Tabel Rekomendasi", unsafe_allow_html=True)

                    if st.session_state['filter_divisi'] == "Semua Divisi":
                        st.caption("Tabel menampilkan ranking rekomendasi utama berdasarkan hasil Profile Matching.")
                    else:
                        st.caption(f"Tabel menampilkan ranking talenta untuk divisi {st.session_state['filter_divisi']} berdasarkan nilai asli syarat utama, NCF, dan kecocokan divisi.")

                st.dataframe(df_klas, hide_index=True, use_container_width=True)
            else:
                st.warning(f"Belum ada data untuk divisi: **{st.session_state['filter_divisi']}**")

    # ---------------------------------------------------------
    # MODUL TAMBAHAN: OPTIMASI KAPASITAS BILP (TAHAP 2 SPK)
    # ---------------------------------------------------------
    def render_tab_optimasi_bilp():
        st.markdown("""
        <div style="background:#FFFFFF;border:1px solid #BFDBFE;border-left:4px solid #2563EB;border-radius:10px;padding:14px 16px;margin-bottom:14px;">
            <div style="font-size:13px;font-weight:700;color:#1E3A8A;margin-bottom:6px;">⚖️ Tahap 2: Optimasi Penempatan Berkapasitas (Binary Integer Linear Programming / BILP)</div>
            <div style="font-size:12px;color:#475569;line-height:1.7;">
                Modul ini menggunakan skor kecocokan <strong>Profile Matching (S<sub>id</sub>)</strong> sebagai input ke dalam model optimasi
                <strong>BILP</strong> (solver eksak <em>HiGHS</em> via <code>scipy.optimize.milp</code>) untuk memaksimalkan total kecocokan seluruh anggota
                sekaligus menjaga jumlah anggota tiap divisi tetap berada dalam batas kapasitas minimal (<strong>L<sub>d</sub></strong>) dan maksimal (<strong>U<sub>d</sub></strong>),
                serta memecah skor seri (<em>ties</em>) secara transparan menggunakan preferensi minat awal (<strong>&epsilon;</strong>).
            </div>
        </div>
        """, unsafe_allow_html=True)

        if not SCIPY_AVAILABLE:
            st.error("⚠️ Pustaka `scipy` belum terpasang di lingkungan Streamlit ini. Tambahkan `scipy>=1.9.0` dan `numpy` ke file `requirements.txt` pada repositori GitHub Anda lalu deploy ulang.")
            return

        # 1. Pilih Sumber Data (Database MySQL atau Upload Excel GForm)
        sumber_data = st.radio(
            "📂 Pilih Sumber Data Evaluasi BILP:",
            options=[
                "🗄️ Data Langsung dari Database MySQL (Siswa dengan 5 Nilai Lengkap)",
                "📄 Upload Excel GForm (Simulasi 40 Anggota — Sesuai Artikel)"
            ],
            horizontal=True,
            key="bilp_sumber_data"
        )

        df_input = pd.DataFrame()
        mode_db = sumber_data.startswith("🗄️")

        MINAT_MAP = {
            "Syiar": "Syiar",
            "Tilawah": "Tilawah (Kesenian)",
            "Tilawah (Kesenian)": "Tilawah (Kesenian)",
            "Da'i": "Da'i (Kesenian)",
            "Da'i (Kesenian)": "Da'i (Kesenian)",
            "Kaligrafi": "Seni/Kaligrafi",
            "Seni/Kaligrafi": "Seni/Kaligrafi",
            "PSDM": "PSDM",
            "Sosial": "Sosial",
            "Takmir Musholla": "Takmir Musholla",
            "Cerdas Cermat Islam": "CCI (Kesenian)",
            "CCI": "CCI (Kesenian)",
            "CCI (Kesenian)": "CCI (Kesenian)",
            "Tahfidz": "Tahfidz (Kesenian)",
            "Tahfidz (Kesenian)": "Tahfidz (Kesenian)",
        }

        if mode_db:
            cursor.execute("""
                SELECT s.kd_siswa, s.nama_siswa, s.kelas, n.id_kriteria, n.nilai_aktual
                FROM siswa s
                JOIN nilai_siswa n ON s.kd_siswa = n.kd_siswa
                ORDER BY s.kd_siswa ASC, n.id_kriteria ASC
            """)
            rows_db = cursor.fetchall()
            if not rows_db:
                st.warning("⚠️ Belum ada data nilai siswa di database MySQL. Silakan input penilaian 5 kriteria terlebih dahulu atau gunakan mode Upload Excel GForm.")
                return

            grouped = {}
            for r in rows_db:
                kd = r["kd_siswa"]
                if kd not in grouped:
                    grouped[kd] = {
                        "kd_siswa": kd,
                        "Nama Siswa": r["nama_siswa"],
                        "Kelas": str(r["kelas"]),
                        "Minat Awal": "Tidak Ada",
                    }
                grouped[kd][f"K{r['id_kriteria']}"] = int(r["nilai_aktual"])

            valid_rows = [v for v in grouped.values() if all(k in v for k in K_LIST)]
            if not valid_rows:
                st.warning("⚠️ Belum ada siswa yang memiliki kelengkapan nilai pada 5 kriteria (K1–K5) di database.")
                return

            df_input = pd.DataFrame(valid_rows)
            df_input.insert(0, "Kode", [f"M{i:02d}" for i in range(1, len(df_input) + 1)])
            st.info(f"ℹ️ Ditemukan **{len(df_input)} siswa** di database MySQL dengan 5 nilai kriteria lengkap (K1–K5). Anda dapat menambahkan/mengedit kolom *Minat Awal* di bawah jika ingin mengaktifkan pemecah seri berbasis minat.")
        else:
            uploaded_file = st.file_uploader(
                "Unggah file Excel Google Form (contoh: JAWABAN Form Pemetaan Minat & Bakat Anggota Rohis...xlsx)",
                type=["xlsx", "xls"],
                key="bilp_excel_uploader"
            )
            if uploaded_file is None:
                st.info("📌 Silakan unggah file Excel GForm 40 anggota untuk menjalankan simulasi BILP dan uji sensitivitas sesuai artikel.")
                return
            try:
                xls_up = pd.ExcelFile(uploaded_file)
                df_raw = pd.read_excel(uploaded_file, sheet_name=xls_up.sheet_names[0])
                if df_raw.shape[1] < 8:
                    st.error("❌ Format kolom Excel tidak sesuai (minimal 8 kolom: Nama, Kelas, Peminatan Awal, dan 5 kriteria K1–K5).")
                    return
                k_cols = df_raw.columns[3:8]
                tmp = pd.DataFrame()
                tmp["Kode"] = [f"M{i:02d}" for i in range(1, len(df_raw) + 1)]
                tmp["kd_siswa"] = [None] * len(df_raw)
                tmp["Nama Siswa"] = df_raw.iloc[:, 0].astype(str).str.strip()
                tmp["Kelas"] = df_raw.iloc[:, 1].astype(str).str.strip()
                raw_minat = df_raw.iloc[:, 2].astype(str).str.strip()
                tmp["Minat Awal"] = raw_minat.map(lambda x: MINAT_MAP.get(x, "Tidak Ada"))
                for idx_k, col_k in enumerate(k_cols, 1):
                    extracted = df_raw[col_k].astype(str).str.extract(r"\((\d+)\)")[0]
                    if extracted.isnull().any():
                        extracted = pd.to_numeric(df_raw[col_k], errors="coerce")
                    tmp[f"K{idx_k}"] = extracted.astype(int)
                df_input = tmp
                st.success(f"✅ Berhasil memuat **{len(df_input)} anggota** dari berkas Excel (`{uploaded_file.name}`).")
            except Exception as e:
                st.error(f"❌ Gagal membaca berkas Excel: {e}")
                return

        render_divider_arabic()

        # 2. Konfigurasi Parameter Model BILP & Profile Matching
        st.markdown("##### ⚙️ Konfigurasi Parameter Optimasi BILP")
        c_cfg1, c_cfg2, c_cfg3, c_cfg4 = st.columns(4)
        with c_cfg1:
            pilihan_div = st.selectbox(
                "Konfigurasi Divisi:",
                options=["8 Divisi Aktif (Tanpa Sosial)", "9 Divisi (Baseline Aplikasi)"],
                index=0,
                key="bilp_mode_div"
            )
        with c_cfg2:
            rasio_opsi = st.selectbox(
                "Rasio Bobot CF : SF:",
                options=["60:40 (Baseline)", "50:50", "70:30", "80:20"],
                index=0,
                key="bilp_rasio_cfsf"
            )
        with c_cfg3:
            mode_gap_label = st.selectbox(
                "Skema Pembobotan GAP:",
                options=["GAP Konvensional", "GAP Ambang Minimum (GAP ≥ 0 → 5,0)"],
                index=0,
                key="bilp_mode_gap"
            )
        with c_cfg4:
            eps_minat = st.number_input(
                "Bobot Tie-Break Minat (ε):",
                min_value=0.0,
                max_value=0.10,
                value=0.01,
                step=0.01,
                format="%.2f",
                key="bilp_eps_minat",
                help="Nilai 0,01 memecah skor seri sesuai minat awal tanpa mengalahkan selisih kompetensi yang signifikan. Isi 0,00 untuk BILP murni."
            )

        div_list = [d for d in TARGET_DIVISI.keys() if d != "Sosial"] if pilihan_div.startswith("8") else list(TARGET_DIVISI.keys())
        alpha_map = {"50:50": 0.50, "60:40 (Baseline)": 0.60, "70:30": 0.70, "80:20": 0.80}
        alpha_cf = alpha_map[rasio_opsi]
        mode_gap = "minimum" if "Minimum" in mode_gap_label else "konvensional"

        N = len(df_input)
        D = len(div_list)

        # Opsional: Edit minat awal jika dari DB
        if mode_db:
            with st.expander("📝 Opsional: Atur Minat Awal Siswa (Untuk Tie-Breaker ε)", expanded=False):
                st.caption("Database tidak menyimpan kolom minat awal. Anda dapat memilih minat awal siswa di sini sebelum menjalankan BILP, atau biarkan 'Tidak Ada' untuk optimasi berbasis kompetensi murni.")
                opsi_minat = ["Tidak Ada"] + div_list
                df_edit_view = df_input[["Kode", "Nama Siswa", "Kelas", "K1", "K2", "K3", "K4", "K5", "Minat Awal"]].copy()
                edited = st.data_editor(
                    df_edit_view,
                    column_config={
                        "Minat Awal": st.column_config.SelectboxColumn("Minat Awal", options=opsi_minat, required=True)
                    },
                    disabled=["Kode", "Nama Siswa", "Kelas", "K1", "K2", "K3", "K4", "K5"],
                    hide_index=True,
                    use_container_width=True,
                    key="bilp_editor_minat_db"
                )
                df_input["Minat Awal"] = edited["Minat Awal"].values

        # 3. Pengaturan Batas Kapasitas Divisi (Seragam atau Kustom per Divisi)
        mode_kap = st.radio(
            "📏 Pengaturan Batas Kapasitas per Divisi (L_d s.d. U_d):",
            options=["Seragam untuk Semua Divisi (Simulasi Berimbang)", "Kustom per Divisi"],
            horizontal=True,
            key="bilp_mode_kap"
        )

        default_L = max(0, (N // D) - 1) if (N == 40 and D == 8) else (N // D)
        default_U
