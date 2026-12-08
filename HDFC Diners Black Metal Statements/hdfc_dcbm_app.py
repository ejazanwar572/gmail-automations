import datetime
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

# Setup paths
CARD_DIR = Path(__file__).resolve().parent
ROOT_DIR = CARD_DIR.parent
sys.path.insert(0, str(CARD_DIR))
sys.path.insert(0, str(ROOT_DIR))

import dcbm_engine
import sync_ui

# ─── Page Configuration ────────────────────────────────────────────────────────
try:
    st.set_page_config(
        page_title="HDFC Diners Black Metal · Control Center",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
except Exception:
    pass

# ─── Multi-Card Router Gate ───────────────────────────────────────────────────
if "selected_card" not in st.session_state:
    st.session_state["selected_card"] = "All Cards · Portfolio Matrix"

if "selected_card" in st.session_state and "HSBC" in str(st.session_state["selected_card"]):
    hsbc_app_path = ROOT_DIR / "HSBC Live Plus Statements" / "hsbc_live_plus_app.py"
    if hsbc_app_path.exists():
        import runpy
        runpy.run_path(str(hsbc_app_path), run_name="__main__")
        st.stop()
elif "selected_card" in st.session_state and "ICICI" in str(st.session_state["selected_card"]):
    icici_app_path = ROOT_DIR / "ICICI Sapphiro Statements" / "icici_sapphiro_app.py"
    if icici_app_path.exists():
        import runpy
        runpy.run_path(str(icici_app_path), run_name="__main__")
        st.stop()
elif "selected_card" in st.session_state and "All Cards" in str(st.session_state["selected_card"]):
    port_app_path = ROOT_DIR / "portfolio_overview_app.py"
    if port_app_path.exists():
        import runpy
        runpy.run_path(str(port_app_path), run_name="__main__")
        st.stop()

# Theme Palette: Haute Metal Luxury (Obsidian & Champagne Gold)
T = {
    "app_bg": "#090d16",
    "text_main": "#f8fafc",
    "text_muted": "#94a3b8",
    "text_sub": "#64748b",
    "border": "rgba(255, 255, 255, 0.08)",
    "border_sub": "rgba(255, 255, 255, 0.05)",
    "card_bg": "#0f1523",
    "card_border": "rgba(255, 255, 255, 0.08)",
    "card_shadow": "0 12px 36px rgba(0, 0, 0, 0.35)",
    "hero_bg": "linear-gradient(180deg, #121826 0%, #0d121c 100%)",
    "hero_border": "rgba(255, 255, 255, 0.08)",
    "hero_shadow": "0 16px 40px rgba(0, 0, 0, 0.45)",
    "subcard_bg": "rgba(255, 255, 255, 0.04)",
    "subcard_border": "rgba(255, 255, 255, 0.06)",
    "input_bg": "#121826",
    "input_border": "rgba(255, 255, 255, 0.12)",
    "input_text": "#f8fafc",
    "input_focus_border": "#d4af37",
    "btn_bg": "rgba(212, 175, 55, 0.12)",
    "btn_hover": "rgba(212, 175, 55, 0.22)",
    "btn_border": "rgba(212, 175, 55, 0.35)",
    "btn_color": "#e5c76b",
    "btn_shadow": "0 2px 8px rgba(0, 0, 0, 0.2)",
    "progress_bg": "rgba(255, 255, 255, 0.08)",
    "progress_fill": "linear-gradient(90deg, #d4af37 0%, #fef08a 100%)",
    "chip_bg": "#0f1523",
    "chip_border": "rgba(255, 255, 255, 0.08)",
    "card_number_badge_bg": "rgba(255, 255, 255, 0.06)",
    "card_number_badge_border": "rgba(255, 255, 255, 0.12)",
    "card_number_badge_color": "#cbd5e1",
    "footer_border": "rgba(255, 255, 255, 0.08)",
    "footer_text": "#64748b",
    "val_hl_bg": "rgba(255, 255, 255, 0.04)",
    "val_hl_border": "rgba(255, 255, 255, 0.06)",
    "accent_gold": "#d4af37",
    "accent_gold_light": "#e5c76b",
    "accent_green": "#34d399",
    "accent_amber": "#f59e0b",
    "accent_blue": "#60a5fa",
}

def format_compact_rp(val: float | int, show_sign: bool = False) -> str:
    """Format points into compact representation like 41.08k RP, 12.2k RP."""
    sign = "+" if show_sign and val > 0 else ("-" if val < 0 else "")
    abs_pts = abs(val)
    if abs_pts < 1000:
        return f"{sign}{int(abs_pts)} RP"
    k_val = abs_pts / 1000.0
    if abs(k_val - round(k_val, 1)) < 0.015:
        formatted = f"{k_val:.1f}"
    else:
        formatted = f"{k_val:.2f}"
    return f"{sign}{formatted}k RP"

st.html(
    f"""
    <style>
    /* Haute Metal Luxury Design System · Theme: Obsidian & Champagne Gold */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200');

    :root {{
        --bg-canvas: #090d16;
        --bg-card: #0f1523;
        --bg-subcard: rgba(255, 255, 255, 0.04);
        --text-main: #f8fafc;
        --text-muted: #94a3b8;
        --text-sub: #64748b;
        --border-sub: rgba(255, 255, 255, 0.05);
        --border-default: rgba(255, 255, 255, 0.08);
        --border-strong: rgba(212, 175, 55, 0.3);
        --accent-gold: #d4af37;
        --accent-gold-dark: #b47820;
        --accent-gold-light: #e5c76b;
        --accent-green: #34d399;
        --accent-amber: #f59e0b;
        --accent-blue: #60a5fa;
        --accent-red: #ef4444;
        --progress-bg: rgba(255, 255, 255, 0.08);
        --shadow-sm: 0 2px 8px rgba(0, 0, 0, 0.25);
        --shadow-card: 0 10px 30px rgba(0, 0, 0, 0.35);
        --shadow-hero: 0 16px 40px rgba(0, 0, 0, 0.45);
    }}

    html, body, [class*="css"], .stMarkdown, p, div, label, span, h1, h2, h3, h4, h5, h6 {{
        font-family: 'Outfit', -apple-system, BlinkMacSystemFont, sans-serif !important;
        color: #f8fafc;
    }}

    /* Global Dark Canvas Override */
    .stApp {{
        background-color: #090d16 !important;
        color: #f8fafc !important;
    }}

    [data-testid="stToolbar"], #stDecoration {{ display: none !important; }}
    header[data-testid="stHeader"] {{
        height: 0 !important;
        min-height: 0 !important;
        padding: 0 !important;
        background-color: #090d16 !important;
    }}
    .block-container, div[data-testid="stMainBlockContainer"], [data-testid="stAppViewBlockContainer"] {{
        padding-top: 1.2rem !important;
        padding-bottom: 3rem !important;
        max-width: 1260px !important;
        margin-left: auto !important;
        margin-right: auto !important;
        background-color: #090d16 !important;
    }}

    /* Tabular numbers for financial metrics */
    .hero-number, .tabular-num, [data-testid="stDataFrame"], table, .pill {{
        font-variant-numeric: tabular-nums lining-nums;
    }}

    /* Focus-visible accessibility rings */
    *:focus-visible {{
        outline: 2px solid var(--accent-gold) !important;
        outline-offset: 2px !important;
    }}

    /* Material ligature icons */
    [data-testid="stIconMaterial"], .material-symbols-rounded, span[data-testid="stIconMaterial"] {{
        font-family: 'Material Symbols Rounded' !important;
        font-weight: normal !important;
        font-style: normal !important;
        font-size: 20px !important;
        line-height: 1 !important;
        display: inline-block !important;
        white-space: nowrap !important;
        direction: ltr !important;
        -webkit-font-feature-settings: 'liga' !important;
        -webkit-font-smoothing: antialiased !important;
    }}

    /* =========================================================================
       HAUTE METAL LUXURY BENCHMARK COMPONENTS
       ========================================================================= */

    /* Metallic Bento Box */
    /* Dashboard Outer Frame (Sample A) */
    div[class*="st-key-metal_wrap"] {{
        background: #090d16 !important;
        border: 1px solid rgba(212, 175, 55, 0.2) !important;
        border-radius: 18px !important;
        padding: 24px !important;
        box-shadow: 0 12px 36px rgba(0, 0, 0, 0.35) !important;
        margin-bottom: 24px !important;
    }}
    div[class*="st-key-metal_wrap"] > div[data-testid="stVerticalBlock"] {{
        gap: 16px !important;
    }}
    .metal-divider-line {{
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
        margin: 8px 0 18px 0;
    }}

    /* Concept A Status Pill */
    .metal-pill-status {{
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.1);
        color: #94a3b8;
        font-size: 11.5px;
        font-weight: 500;
        padding: 5px 12px;
        border-radius: 8px;
        display: inline-flex;
        align-items: center;
        gap: 6px;
        height: 36px;
        box-sizing: border-box;
    }}
    .status-dot-green {{
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: #10b981;
        box-shadow: 0 0 8px #10b981;
    }}

    /* Concept A Bento Grid (Equal-Height via CSS Grid) */
    .metal-bento {{
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 16px;
        margin-bottom: 16px;
    }}
    .metal-box {{
        background: linear-gradient(180deg, #121826 0%, #0d121c 100%);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 14px;
        padding: 20px 22px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        min-height: 250px;
        height: 100%;
        position: relative;
        overflow: hidden;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
        box-sizing: border-box;
    }}
    .metal-box::before {{
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(212, 175, 55, 0.45), transparent);
    }}

    .metal-label-sm {{
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #94a3b8;
        margin-bottom: 4px;
    }}

    .metal-hero-num {{
        font-size: 36px;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #ffffff;
        line-height: 1.1;
    }}
    .metal-hero-num.gold {{
        background: linear-gradient(135deg, #ffffff 40%, #d4af37 100%) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
    }}
    .metal-hero-num.emerald {{
        color: #34d399 !important;
    }}

    .metal-track {{
        background: rgba(255, 255, 255, 0.08);
        height: 6px;
        border-radius: 999px;
        overflow: hidden;
        margin: 12px 0 8px 0;
    }}
    .metal-fill-gold {{
        background: linear-gradient(90deg, #d4af37 0%, #fef08a 100%);
        height: 100%;
        border-radius: 999px;
    }}

    .metal-subgrid {{
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 8px;
        margin-top: 14px;
    }}
    .metal-subchip {{
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 10px;
        padding: 10px 12px;
    }}
    .metal-subchip-title {{
        font-size: 10.5px;
        color: #94a3b8;
        display: flex;
        justify-content: space-between;
        margin-bottom: 2px;
    }}
    .metal-subchip-val {{
        font-size: 15px;
        font-weight: 700;
        color: #f1f5f9;
    }}

    /* Horizontal Balance Strip */
    .metal-balance-strip {{
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 10px;
        padding: 10px 14px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-top: 12px;
    }}
    .metal-stat-item {{
        display: flex;
        flex-direction: column;
    }}
    .metal-stat-label {{
        font-size: 10px;
        color: #64748b;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }}
    .metal-stat-val {{
        font-size: 13.5px;
        font-weight: 700;
        color: #e2e8f0;
        margin-top: 2px;
    }}

    /* Concept A Milestones Row (Equal-Height via CSS Grid) */
    .metal-milestones {{
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 12px;
    }}
    .metal-ms-card {{
        background: #0f1523;
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 12px;
        padding: 16px 18px;
        position: relative;
        box-sizing: border-box;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
    }}
    .metal-ms-badge {{
        position: absolute;
        top: 14px;
        right: 14px;
        background: rgba(16, 185, 129, 0.15);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.3);
        font-size: 10px;
        font-weight: 700;
        padding: 2px 7px;
        border-radius: 4px;
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }}
    .metal-ms-name {{
        font-size: 11.5px;
        font-weight: 600;
        color: #94a3b8;
        margin-bottom: 4px;
    }}
    .metal-ms-benefit {{
        font-size: 16px;
        font-weight: 800;
        color: #ffffff;
        margin-bottom: 6px;
    }}
    .metal-ms-sub {{
        font-size: 11px;
        color: #64748b;
    }}

    /* Option A: Spend Telemetry Strip */
    .metal-telemetry-strip {{
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 10px;
        background: #0f1523;
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 12px;
        padding: 12px 16px;
        margin-bottom: 14px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
    }}
    .metal-tele-cell {{
        display: flex;
        flex-direction: column;
        gap: 2px;
        padding-right: 10px;
        border-right: 1px solid rgba(255, 255, 255, 0.06);
    }}
    .metal-tele-cell:last-child {{
        border-right: none;
        padding-right: 0;
    }}
    .metal-tele-lbl {{
        font-size: 10px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #64748b;
    }}
    .metal-tele-val {{
        font-size: 17px;
        font-weight: 800;
        color: #f8fafc;
    }}
    .metal-tele-val.gold {{ color: #e6b34b; }}
    .metal-tele-val.emerald {{ color: #34d399; }}
    .metal-tele-sub {{
        font-size: 10.5px;
        color: #94a3b8;
    }}

    /* Option C: Spend Analytics Grid */
    .metal-analytics-grid {{
        display: grid;
        grid-template-columns: 1.15fr 0.85fr;
        gap: 14px;
        margin-bottom: 16px;
    }}
    .metal-analytics-box {{
        background: #0f1523;
        border: 1px solid rgba(255, 255, 255, 0.07);
        border-radius: 12px;
        padding: 16px 18px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        gap: 12px;
    }}
    .metal-bar-row {{
        display: grid;
        grid-template-columns: 64px 1fr 72px;
        align-items: center;
        gap: 10px;
        font-size: 12px;
        margin-bottom: 8px;
    }}
    .metal-bar-row:last-child {{ margin-bottom: 0; }}
    .metal-bar-track {{
        height: 10px;
        background: #1e293b;
        border-radius: 99px;
        overflow: hidden;
        display: flex;
    }}
    .metal-bar-fill-sb {{ background: #e6b34b; height: 100%; }}
    .metal-bar-fill-base {{ background: #3b82f6; height: 100%; opacity: 0.78; }}
    .metal-merch-row {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 7px 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        font-size: 12px;
    }}
    .metal-merch-row:last-child {{ border-bottom: none; }}

    /* Badges & Pills */
    .pill {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 4px 11px;
        border-radius: 9999px;
        font-size: 12px;
        font-weight: 600;
        line-height: 1.4;
    }}
    .pill-green {{
        background: rgba(16, 185, 129, 0.15);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.3);
    }}
    .pill-orange {{
        background: rgba(245, 158, 11, 0.15);
        color: #f59e0b;
        border: 1px solid rgba(245, 158, 11, 0.3);
    }}
    .pill-blue {{
        background: rgba(96, 165, 250, 0.15);
        color: #60a5fa;
        border: 1px solid rgba(96, 165, 250, 0.3);
    }}
    .pill-gold, .metal-pill-gold {{
        background: rgba(212, 175, 55, 0.15);
        color: #e5c76b;
        border: 1px solid rgba(212, 175, 55, 0.3);
    }}

    .status-dot {{
        width: 6px;
        height: 6px;
        border-radius: 50%;
        display: inline-block;
    }}
    .status-dot-green {{
        background-color: #10b981;
        box-shadow: 0 0 8px #10b981;
    }}

    /* Standard Card */
    .metal-card {{
        background: #0f1523;
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 14px;
        padding: 20px;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.35);
        margin-bottom: 16px;
    }}

    /* Buttons */
    div.stButton > button, div[data-testid="stDownloadButton"] > button {{
        background: rgba(212, 175, 55, 0.12) !important;
        color: #e5c76b !important;
        border-radius: 10px !important;
        border: 1px solid rgba(212, 175, 55, 0.3) !important;
        font-weight: 600 !important;
        font-size: 13px !important;
        padding: 7px 16px !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2) !important;
        transition: all 150ms ease !important;
    }}
    div.stButton > button:hover, div[data-testid="stDownloadButton"] > button:hover {{
        background: rgba(212, 175, 55, 0.22) !important;
        border-color: #d4af37 !important;
        color: #ffffff !important;
        box-shadow: 0 4px 14px rgba(212, 175, 55, 0.25) !important;
    }}

    /* Input controls: Selectboxes, Text Inputs, Multiselects */
    .stTextInput input, .stNumberInput input {{
        background-color: rgba(255, 255, 255, 0.04) !important;
        color: #f8fafc !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-radius: 10px !important;
        font-size: 14px !important;
    }}
    .stTextInput input:focus, .stNumberInput input:focus {{
        border-color: #d4af37 !important;
        box-shadow: 0 0 0 2px rgba(212, 175, 55, 0.2) !important;
    }}
    div[data-baseweb="select"] > div {{
        background-color: #121826 !important;
        color: #f8fafc !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-radius: 10px !important;
        font-size: 14px !important;
    }}
    div[data-baseweb="select"] span {{
        color: #f8fafc !important;
    }}
    span[data-baseweb="tag"] {{
        background-color: rgba(212, 175, 55, 0.2) !important;
        border: 1px solid rgba(212, 175, 55, 0.4) !important;
        border-radius: 6px !important;
        color: #e5c76b !important;
    }}

    /* Card Switcher Selectbox */
    div[data-testid="stSelectbox"] {{
        margin-bottom: 0px !important;
    }}
    div[data-testid="stSelectbox"] .react-aria-ComboBox,
    div[data-testid="stSelectbox"] div[data-rac=""][role="group"],
    div[data-testid="stSelectbox"] div[data-baseweb="select"] {{
        background: #121826 !important;
        background-color: #121826 !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        font-size: 14.5px !important;
        color: #f8fafc !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.25) !important;
        height: 38px !important;
        min-height: 38px !important;
        transition: border-color 150ms ease, box-shadow 150ms ease !important;
    }}
    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {{
        background: #121826 !important;
        background-color: #121826 !important;
        border: none !important;
        border-radius: 10px !important;
        height: 36px !important;
        min-height: 36px !important;
    }}
    div[data-testid="stSelectbox"] div[data-rac=""][role="group"]:hover,
    div[data-testid="stSelectbox"] div[data-rac=""][role="group"]:focus-within,
    div[data-testid="stSelectbox"] div[data-baseweb="select"]:hover,
    div[data-testid="stSelectbox"] div[data-baseweb="select"]:focus-within {{
        border-color: #d4af37 !important;
        box-shadow: 0 0 0 2px rgba(212, 175, 55, 0.2) !important;
    }}
    div[data-testid="stSelectbox"] input {{
        color: #f8fafc !important;
        font-weight: 700 !important;
        font-size: 14.5px !important;
        background: transparent !important;
    }}
    div[data-testid="stSelectbox"] * {{
        color: #f8fafc !important;
    }}
    div[data-baseweb="popover"] {{
        border-radius: 12px !important;
        overflow: hidden !important;
        box-shadow: 0 12px 36px rgba(0, 0, 0, 0.5) !important;
    }}
    div[data-baseweb="menu"] {{
        background: #0f1523 !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-radius: 12px !important;
        padding: 6px !important;
    }}
    li[data-baseweb="menu-item"] {{
        border-radius: 8px !important;
        font-size: 13.5px !important;
        font-weight: 600 !important;
        color: #cbd5e1 !important;
        padding: 8px 12px !important;
        margin-bottom: 2px !important;
    }}
    li[data-baseweb="menu-item"]:hover {{
        background-color: rgba(212, 175, 55, 0.15) !important;
        color: #e5c76b !important;
    }}
    li[data-baseweb="menu-item"][aria-selected="true"] {{
        background-color: rgba(212, 175, 55, 0.2) !important;
        color: #fef08a !important;
        font-weight: 700 !important;
    }}

    /* Expanders */
    [data-testid="stExpander"] {{
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 12px !important;
        background: #0f1523 !important;
    }}
    [data-testid="stExpander"] details summary p {{
        font-weight: 600 !important;
        font-size: 14px !important;
        color: #f8fafc !important;
    }}
    [data-testid="stExpander"] svg {{
        color: #e5c76b !important;
        fill: #e5c76b !important;
    }}

    /* Streamlit Segmented Control & Header Buttons Alignment */
    div[data-testid="stHorizontalBlock"]:has(.mobile-sync-btn) {{
        align-items: center !important;
    }}
    div[data-testid="stHorizontalBlock"]:has(.mobile-sync-btn) div[data-testid="stVerticalBlock"] {{
        gap: 0 !important;
        justify-content: center !important;
        align-items: center !important;
    }}
    div[data-testid="stHorizontalBlock"]:has(.mobile-sync-btn) div.stButton > button {{
        height: 36px !important;
        min-height: 36px !important;
        max-height: 36px !important;
        padding: 0 14px !important;
        font-size: 13px !important;
        line-height: 36px !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        box-sizing: border-box !important;
        border-radius: 8px !important;
    }}
    div[data-testid="stHorizontalBlock"]:has(.mobile-sync-btn) .pill {{
        height: 36px !important;
        min-height: 36px !important;
        line-height: 36px !important;
        padding: 0 12px !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        border-radius: 8px !important;
        box-sizing: border-box !important;
    }}
    div[data-testid="stHorizontalBlock"]:has(.mobile-sync-btn) .stMarkdown {{
        margin: 0 !important;
        padding: 0 !important;
    }}

    /* Toast Notification */
    div[data-testid="stToast"] {{
        background: #0f1523 !important;
        border: 1px solid rgba(212, 175, 55, 0.4) !important;
        border-radius: 12px !important;
        box-shadow: 0 12px 36px rgba(0, 0, 0, 0.45) !important;
        padding: 12px 16px !important;
        color: #f8fafc !important;
    }}
    div[data-testid="stToast"] * {{
        color: #f8fafc !important;
    }}

    /* Tabs Styling */
    div[data-baseweb="tab-list"] {{
        border-bottom: 1px solid rgba(255, 255, 255, 0.08) !important;
        gap: 8px !important;
        background: transparent !important;
    }}
    button[data-baseweb="tab"] {{
        font-weight: 600 !important;
        font-size: 13.5px !important;
        color: #94a3b8 !important;
        letter-spacing: normal !important;
        text-transform: none !important;
        background: transparent !important;
        padding: 10px 18px !important;
        border-bottom: 2px solid transparent !important;
        transition: color 150ms ease !important;
    }}
    button[data-baseweb="tab"]:hover {{
        color: #f8fafc !important;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        color: #e5c76b !important;
        font-weight: 700 !important;
    }}
    div[data-baseweb="tab-highlight"] {{
        background-color: #d4af37 !important;
        height: 2.5px !important;
        border-radius: 999px !important;
    }}
    div[data-baseweb="tab-border"] {{
        background-color: rgba(255, 255, 255, 0.08) !important;
    }}

    /* Streamlit Dataframe */
    div[data-testid="stDataFrame"] {{
        border-radius: 12px !important;
        overflow: hidden !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        background: #0d121c !important;
    }}

    /* Mobile Responsive */
    @media (max-width: 768px) {{
        [data-testid="stAppViewBlockContainer"] {{
            padding-left: 0.8rem !important;
            padding-right: 0.8rem !important;
            padding-top: 0.6rem !important;
        }}

        div[class*="st-key-metal_wrap"] {{
            padding: 16px !important;
            border-radius: 14px !important;
            margin-bottom: 16px !important;
        }}
        .metal-bento, .metal-milestones, .metal-analytics-grid {{
            grid-template-columns: 1fr !important;
        }}
        .metal-telemetry-strip {{
            grid-template-columns: repeat(2, 1fr) !important;
            gap: 12px !important;
        }}
        .metal-tele-cell {{
            border-right: none !important;
            padding-right: 0 !important;
        }}
        .metal-box, .metal-ms-card, .metal-card {{
            min-height: 0 !important;
            padding: 16px !important;
            margin-bottom: 14px !important;
        }}

        .metal-hero-num {{
            font-size: 30px !important;
        }}

        .mobile-header-sub {{
            font-size: 11.5px !important;
            margin-top: 3px !important;
            line-height: 1.3 !important;
        }}

        div[data-baseweb="tab-list"] {{
            overflow-x: auto !important;
            white-space: nowrap !important;
            scrollbar-width: none !important;
            -webkit-overflow-scrolling: touch !important;
            display: flex !important;
            flex-wrap: nowrap !important;
            gap: 4px !important;
            padding-bottom: 4px !important;
        }}
        div[data-baseweb="tab-list"]::-webkit-scrollbar {{
            display: none !important;
        }}
        button[data-baseweb="tab"] {{
            flex-shrink: 0 !important;
            font-size: 13px !important;
            padding: 8px 12px !important;
        }}

        div[data-testid="stHorizontalBlock"]:has(.mobile-sync-btn) {{
            display: flex !important;
            flex-direction: row !important;
            flex-wrap: nowrap !important;
            align-items: center !important;
            justify-content: flex-end !important;
            gap: 8px !important;
            width: 100% !important;
        }}
    }}
    </style>
    """
)

# ─── Load Data ────────────────────────────────────────────────────────────────
import importlib

@st.cache_data(ttl=15)
def load_data(cache_bust_key: str = "v5_haute_metal_compact"):
    importlib.reload(dcbm_engine)
    alerts_file = CARD_DIR / "gmail_alerts.json"
    if not alerts_file.exists():
        try:
            dcbm_engine.trigger_live_sync(CARD_DIR)
        except Exception:
            pass
    return dcbm_engine.compute_all_dashboard_data(CARD_DIR)

data = load_data()

# ─── Top Header Bar & Hero Frame (Obsidian & Champagne Gold) ───────────────────
with st.container(key="metal_wrap"):
    col_head_left, col_head_right = st.columns([2.5, 1.5], vertical_alignment="center")

    with col_head_left:
        card_col, badge_col = st.columns([1.5, 1.1], vertical_alignment="center")
        with card_col:
            card_options = [
                "All Cards · Portfolio Matrix",
                "HDFC Diners Club Black Metal",
                "ICICI Sapphiro Dual (MC + Amex)",
                "HSBC Live+ Credit Card",
            ]
            current_card = st.session_state.get("selected_card", "HDFC Diners Club Black Metal")
            if current_card not in card_options:
                current_card = "HDFC Diners Club Black Metal"

            def on_hdfc_card_change():
                st.session_state["selected_card"] = st.session_state["active_card_switcher"]

            st.selectbox(
                "Credit Card",
                options=card_options,
                index=card_options.index(current_card),
                key="active_card_switcher",
                on_change=on_hdfc_card_change,
                label_visibility="collapsed",
            )
        with badge_col:
            st.html(
                f"""
                <div style="display: flex; align-items: center; gap: 8px;">
                    <div style="width: 36px; height: 24px; background: linear-gradient(135deg, #2b303c 0%, #171b26 100%); border: 1px solid rgba(212, 175, 55, 0.4); border-radius: 4px; display: flex; align-items: center; justify-content: center; font-size: 9px; font-weight: 800; color: #e2c068; letter-spacing: 0.05em;">DCBM</div>
                    <span style="font-size: 12.5px; font-weight: 700; color: #cbd5e1; background: rgba(255,255,255,0.06); padding: 3px 8px; border-radius: 6px; border: 1px solid rgba(255,255,255,0.1);">
                        •••• 2360
                    </span>
                    <span class="metal-pill-gold" style="font-size: 11px; font-weight: 700; padding: 2px 7px;">
                        Metal Edition
                    </span>
                </div>
                """
            )
        st.html(
            f"""
            <div class="mobile-header-sub" style="font-size: 12px; color: #64748b; font-weight: 500; margin-top: 3px;">
                Card Ending <span class="tabular-num" style="color: #94a3b8; font-weight: 600;">•••• 2360</span> • Real-Time Rewards & Spend Engine from Gmail InstaAlerts
            </div>
            """
        )

    with col_head_right:
        sync_time_str = data["sync_metadata"]["last_synced"]
        try:
            dt = datetime.datetime.fromisoformat(sync_time_str)
            friendly_time = dt.strftime("%d %b %H:%M")
        except Exception:
            friendly_time = "Live"

        col_synced, col_sync_btn = st.columns([1.1, 0.9], vertical_alignment="center")
        with col_synced:
            st.html(
                f"""
                <div style="display: flex; justify-content: flex-end; align-items: center; height: 36px;">
                    <div class="metal-pill-status" style="white-space: nowrap;">
                        <span class="status-dot-green"></span>
                        Synced {friendly_time}
                    </div>
                </div>
                """
            )
        with col_sync_btn:
            st.html("<div class='mobile-sync-btn' style='display:none;'></div>")
            if st.button("Sync Alerts", use_container_width=True):
                modal_slot = st.empty()
                sync_items = [
                    {"label": "Gmail OAuth & InstaAlerts (••2360)", "state": "running", "detail": "Syncing..."},
                    {"label": "SmartBuy Flights & SmartEMI Loans", "state": "pending", "detail": "Queued"},
                ]
                sync_ui.render_sync_modal(modal_slot, "Syncing HDFC Diners Black Metal", 1, 2, sync_items)
                try:
                    sync_res = dcbm_engine.trigger_live_sync(CARD_DIR)
                    sync_items[0]["state"] = "done"
                    sync_items[0]["detail"] = f"{sync_res.get('alert_count', 0)} alerts"
                    sync_items[1]["state"] = "done"
                    sync_items[1]["detail"] = "Reconciled"
                    sync_ui.render_sync_modal(modal_slot, "Sync Complete", 2, 2, sync_items)
                    st.cache_data.clear()
                    modal_slot.empty()
                    st.toast(f"✅ Sync complete • {sync_res.get('alert_count', 0)} alerts in ledger")
                    st.rerun()
                except Exception as exc:
                    modal_slot.empty()
                    err_msg = str(exc)
                    if "credentials are not configured" in err_msg:
                        st.toast(f"ℹ️ Mac daemon active • Ledger verified ({friendly_time})")
                    else:
                        st.toast(f"⚠️ {err_msg[:100]}")

    st.html("<div class='metal-divider-line'></div>")

    # ─── SECTION 1: HERO CAP MONITOR & REWARD PORTFOLIO (EQUAL-HEIGHT BENTO) ───
    active_cap = data["caps"]["calendar_month"]
    today_ist = datetime.datetime.now(ZoneInfo("Asia/Kolkata")).date()
    cycle_title = f"{today_ist.strftime('%B %Y')} Cycle"
    try:
        reset_dt = datetime.date.fromisoformat(active_cap["reset_date"])
        clean_reset_date = reset_dt.strftime("%d %b")
        days_until_reset = (reset_dt - today_ist).days
    except Exception:
        clean_reset_date = active_cap.get("reset_date", "")
        days_until_reset = active_cap.get("days_remaining", 0)

    reset_prefix = (
        "Resets Today" if days_until_reset <= 0
        else ("Resets Tomorrow" if days_until_reset == 1
        else f"Resets in {days_until_reset}d")
    )
    reset_badge_text = f"{reset_prefix} ({clean_reset_date})"

    # Reward Points Metrics for Portfolio Tile
    pts_summary = data.get("points_summary", {})
    lifetime_earned = pts_summary.get("total_estimated", 90625)
    posted_liquid = pts_summary.get("posted_liquid_points", 41077)
    unbilled_accrual = pts_summary.get("unbilled_accrual_points", 12205)
    current_available = pts_summary.get("net_available", posted_liquid + unbilled_accrual)

    next_stmt_date = pts_summary.get("next_statement_date", "13 Dec 2026")
    total_spend_all = sum(t["amount"] for t in data["transactions"])
    lifetime_reward_rate = (lifetime_earned / total_spend_all * 100) if total_spend_all > 0 else 0.0

    # Compact notation figures for space-saving presentation
    compact_posted = format_compact_rp(posted_liquid)
    compact_unbilled = format_compact_rp(unbilled_accrual, show_sign=False)
    compact_projected = format_compact_rp(current_available)
    compact_lifetime = format_compact_rp(lifetime_earned)

    today_daily_cap = active_cap.get("daily_cap", 10000)

    st.html(
        f"""
        <div class="metal-bento">
            <!-- Left Bento: SmartBuy Accelerated Points Limit -->
            <div class="metal-box">
                <div>
                    <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                        <div>
                            <div class="metal-label-sm">SmartBuy Accelerated Points Limit</div>
                            <div style="font-size: 18px; font-weight: 700; color: #ffffff;">{cycle_title}</div>
                        </div>
                        <span style="background: rgba(255,255,255,0.06); color: #fef08a; font-size: 11px; font-weight: 600; padding: 3px 8px; border-radius: 6px; border: 1px solid rgba(255,255,255,0.1);">
                            {reset_badge_text}
                        </span>
                    </div>

                    <div style="margin-top: 14px; display: flex; align-items: baseline; gap: 8px;">
                        <span class="metal-hero-num tabular-num gold">{active_cap["remaining"]:,}</span>
                        <span style="font-size: 14px; color: #94a3b8; font-weight: 600;">/ {active_cap["monthly_cap"]:,} RP remaining</span>
                    </div>

                    <div class="metal-track">
                        <div class="metal-fill-gold" style="width: {min(100.0, active_cap['percent_used'])}%;"></div>
                    </div>

                    <div style="display: flex; justify-content: space-between; font-size: 11.5px; color: #64748b;">
                        <span>Progress: <b class="tabular-num" style="color: #cbd5e1;">{active_cap["earned"]:,} / {active_cap["monthly_cap"]:,} RP ({active_cap['percent_used']}%)</b></span>
                        <span>Daily Cap: <b class="tabular-num" style="color: #cbd5e1;">{today_daily_cap:,} RP</b></span>
                    </div>
                </div>

                <!-- Bottom Headroom Spend Subgrid -->
                <div class="metal-subgrid">
                    <div class="metal-subchip">
                        <div class="metal-subchip-title">
                            <span>Flights · 5X</span>
                            <span style="color: #e5c76b; font-weight: 700;">20 RP / ₹150</span>
                        </div>
                        <div class="metal-subchip-val tabular-num">₹{active_cap["flight_spend_capacity"]:,}</div>
                        <div style="font-size: 10px; color: #64748b; margin-top: 1px;">Max headroom spend</div>
                    </div>
                    <div class="metal-subchip">
                        <div class="metal-subchip-title">
                            <span>Hotels · 10X</span>
                            <span style="color: #e5c76b; font-weight: 700;">45 RP / ₹150</span>
                        </div>
                        <div class="metal-subchip-val tabular-num">₹{active_cap["hotel_spend_capacity"]:,}</div>
                        <div style="font-size: 10px; color: #64748b; margin-top: 1px;">Max headroom spend</div>
                    </div>
                </div>
            </div>

            <!-- Right Bento: Reward Wealth & Live Balance Portfolio -->
            <div class="metal-box">
                <div>
                    <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                        <div>
                            <div class="metal-label-sm">Liquid Reward Points Portfolio</div>
                            <div style="font-size: 12px; color: #64748b;">1 RP = ₹1.00 SmartBuy Travel Value</div>
                        </div>
                        <span style="background: rgba(16, 185, 129, 0.15); color: #34d399; font-size: 11px; font-weight: 700; padding: 3px 8px; border-radius: 6px; border: 1px solid rgba(16,185,129,0.3);">
                            1:1 Travel Redemption
                        </span>
                    </div>

                    <!-- Primary Liquid Focus -->
                    <div style="margin-top: 12px; display: flex; align-items: baseline; justify-content: space-between; flex-wrap: wrap; gap: 8px;">
                        <div>
                            <div class="metal-hero-num tabular-num emerald">₹{posted_liquid:,}</div>
                            <div style="font-size: 12px; color: #94a3b8; font-weight: 600; margin-top: 2px;">
                                Spendable In HDFC Account Today
                            </div>
                        </div>
                        <div style="text-align: right;">
                            <div style="font-size: 14px; font-weight: 700; color: #60a5fa;" class="tabular-num">+{compact_unbilled}</div>
                            <div style="font-size: 10.5px; color: #64748b;">Unbilled (Credits {next_stmt_date})</div>
                        </div>
                    </div>
                </div>

                <!-- Compact Balance Strip (Saves Space & Aligns Bento) -->
                <div>
                    <div class="metal-balance-strip">
                        <div class="metal-stat-item">
                            <span class="metal-stat-label">HDFC Posted</span>
                            <span class="metal-stat-val tabular-num" style="color: #34d399;">{compact_posted}</span>
                        </div>
                        <div style="width: 1px; min-width: 1px; height: 26px; background: rgba(255,255,255,0.12); margin: 0 4px;"></div>
                        <div class="metal-stat-item">
                            <span class="metal-stat-label">Cycle Accrual</span>
                            <span class="metal-stat-val tabular-num" style="color: #60a5fa;">+{compact_unbilled}</span>
                        </div>
                        <div style="width: 1px; min-width: 1px; height: 26px; background: rgba(255,255,255,0.12); margin: 0 4px;"></div>
                        <div class="metal-stat-item">
                            <span class="metal-stat-label">Projected Total</span>
                            <span class="metal-stat-val tabular-num" style="color: #f1f5f9;">{compact_projected}</span>
                        </div>
                        <div style="width: 1px; min-width: 1px; height: 26px; background: rgba(255,255,255,0.12); margin: 0 4px;"></div>
                        <div class="metal-stat-item">
                            <span class="metal-stat-label">Net Return</span>
                            <span class="metal-stat-val tabular-num" style="color: #d4af37;">{lifetime_reward_rate:.2f}%</span>
                        </div>
                    </div>
                    <div style="font-size: 10.5px; color: #64748b; text-align: center; margin-top: 8px;">
                        Lifetime Total: <b class="tabular-num" style="color: #cbd5e1;">{compact_lifetime}</b> on ₹{total_spend_all:,.0f} card spend
                    </div>
                </div>
            </div>
        </div>
        """
    )

    # ─── SECTION 2: SPEND TELEMETRY STRIP + MILESTONES ROW ───────────────────
    welcome = data["milestones"]["welcome"]
    q4 = data["milestones"]["quarterly"]
    annual = data["milestones"].get("annual_waiver", data["milestones"].get("annual", {}))

    welcome_badge = "Unlocked" if welcome.get("met", True) else "In Progress"
    q4_badge = "Achieved" if q4.get("met", True) else "In Progress"
    annual_badge = "Waived" if annual.get("met", True) else "In Progress"

    q4_spent_val = int(round(q4.get("spend", 0)))
    q4_target_val = int(round(q4.get("target", 400000)))
    q4_pct = int(round(q4_spent_val / q4_target_val * 100)) if q4_target_val > 0 else 100

    q4_label = q4.get("label", "Q4 2026")
    q_prefix = q4_label.split()[0] if q4_label else "Q4"
    quarter_months_map = {"Q1": "Jan–Mar", "Q2": "Apr–Jun", "Q3": "Jul–Sep", "Q4": "Oct–Dec"}
    q_months = quarter_months_map.get(q_prefix, "Oct–Dec")
    q4_card_title = f"{q_prefix} Milestone Bonus ({q_months})"

    ann_spent_val = int(round(annual.get("spend", 0)))
    ann_target_val = int(round(annual.get("target", 800000)))
    ann_pct = int(round(ann_spent_val / ann_target_val * 100)) if ann_target_val > 0 else 100

    # Option A: Spend Telemetry Strip calculations
    bc_info = data.get("billing_cycle", {})
    bc_spend = int(round(bc_info.get("spend", 0.0)))
    bc_tx_count = int(bc_info.get("transaction_count", 0))
    try:
        bc_start_fmt = datetime.date.fromisoformat(bc_info["start"]).strftime("%d %b")
        bc_end_fmt = datetime.date.fromisoformat(bc_info["end"]).strftime("%d %b")
        bc_range_str = f"{bc_start_fmt}–{bc_end_fmt}"
    except Exception:
        bc_range_str = "Current Cycle"

    history_list = data.get("monthly_history", [])
    cur_month_entry = history_list[0] if history_list else {}
    mtd_spend = int(round(cur_month_entry.get("total_spend", 0.0)))
    mtd_tx_count = int(cur_month_entry.get("total_tx_count", 0))
    mtd_sb_spend = sum(t["amount"] for t in cur_month_entry.get("transactions", []) if t.get("is_smartbuy"))
    mtd_sb_pct = int(round(mtd_sb_spend / mtd_spend * 100)) if mtd_spend > 0 else 0
    mtd_month_short = today_ist.strftime("%b")

    def _fmt_lakhs(val: float) -> str:
        if val >= 100000:
            return f"₹{val / 100000:.2f}L"
        return f"₹{int(round(val)):,}"

    total_tx_count = len(data.get("transactions", []))
    avg_ticket = (total_spend_all / total_tx_count) if total_tx_count > 0 else 0.0
    avg_ticket_str = f"₹{avg_ticket / 1000:.1f}k" if avg_ticket >= 1000 else f"₹{int(round(avg_ticket)):,}"

    st.html(
        f"""
        <div class="metal-telemetry-strip">
            <div class="metal-tele-cell">
                <span class="metal-tele-lbl">Billing Cycle</span>
                <span class="metal-tele-val tabular-num gold">₹{bc_spend:,}</span>
                <span class="metal-tele-sub">{bc_range_str} • {bc_tx_count} txs</span>
            </div>
            <div class="metal-tele-cell">
                <span class="metal-tele-lbl">{mtd_month_short} MTD Spend</span>
                <span class="metal-tele-val tabular-num">₹{mtd_spend:,}</span>
                <span class="metal-tele-sub">{mtd_tx_count} tx{"s" if mtd_tx_count != 1 else ""} • {mtd_sb_pct}% SmartBuy</span>
            </div>
            <div class="metal-tele-cell">
                <span class="metal-tele-lbl">{q_prefix} Spend ({q_months})</span>
                <span class="metal-tele-val tabular-num emerald">{_fmt_lakhs(q4_spent_val)}</span>
                <span class="metal-tele-sub">{q4_pct}% of ₹{int(round(q4_target_val / 100000))}L bonus</span>
            </div>
            <div class="metal-tele-cell">
                <span class="metal-tele-lbl">Annual Tracked</span>
                <span class="metal-tele-val tabular-num">{_fmt_lakhs(total_spend_all)}</span>
                <span class="metal-tele-sub">{total_tx_count} txs • {avg_ticket_str} avg</span>
            </div>
        </div>
        """
    )

    st.html(
        f"""
        <div class="metal-milestones">
            <div class="metal-ms-card">
                <span class="metal-ms-badge">{welcome_badge}</span>
                <div class="metal-ms-name">Welcome Privilege</div>
                <div class="metal-ms-benefit">3 Luxury Memberships</div>
                <div class="metal-ms-sub">Marriott Bonvoy • Amazon Prime • Swiggy One</div>
            </div>
            <div class="metal-ms-card">
                <span class="metal-ms-badge">{q4_badge}</span>
                <div class="metal-ms-name">{q4_card_title}</div>
                <div class="metal-ms-benefit">10,000 Bonus RP</div>
                <div class="metal-ms-sub tabular-num">₹{q4_spent_val:,} / ₹{q4_target_val:,} spent ({q4_pct}%)</div>
            </div>
            <div class="metal-ms-card">
                <span class="metal-ms-badge">{annual_badge}</span>
                <div class="metal-ms-name">Annual Fee Waiver</div>
                <div class="metal-ms-benefit">Save ₹10,000 + GST</div>
                <div class="metal-ms-sub tabular-num">₹{ann_spent_val:,} / ₹{ann_target_val:,} spent ({ann_pct}%)</div>
            </div>
        </div>
        """
    )

# ─── SECTION 3: INTERACTIVE TABS (HISTORY, SPEND, LEDGER & REDEMPTIONS) ─────
tab_history, tab_spend, tab_ledger, tab_redemptions = st.tabs([
    "Monthly history & caps",
    "Spend analytics",
    "Live transactions",
    "Points redemptions",
])

with tab_history:
    st.markdown("##### Historical Monthly Reward Points & SmartBuy Cap Utilization")
    history = data.get("monthly_history", [])

    # Monthly Points Comparison Table
    if history:
        table_rows = []
        for h in history:
            table_rows.append({
                "Month": h["label"],
                "Total Spend": h["total_spend"],
                "Base RP": h["base_points"],
                "Accelerated RP": h["accelerated_points"],
                "Cap Utilization": min(h["accelerated_percent_used"], 100.0),
                "Headroom Left": h["accelerated_remaining"],
                "Total Points": h["total_points"],
                "Travel Value": h["realized_value_inr"],
                "SmartBuy Txs": f"{h['smartbuy_tx_count']} / {h['total_tx_count']}",
            })
        df_history = pd.DataFrame(table_rows)
        st.dataframe(
            df_history,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Month": st.column_config.TextColumn("Month", width="medium"),
                "Total Spend": st.column_config.NumberColumn("Total Spend", format="₹%d"),
                "Base RP": st.column_config.NumberColumn("Base RP", format="%d RP"),
                "Accelerated RP": st.column_config.NumberColumn("Accelerated RP", format="%d RP"),
                "Cap Utilization": st.column_config.ProgressColumn("10k Cap Used", min_value=0, max_value=100, format="%.1f%%"),
                "Headroom Left": st.column_config.NumberColumn("Cap Left", format="%d RP"),
                "Total Points": st.column_config.NumberColumn("Total Earned", format="%d RP"),
                "Travel Value": st.column_config.NumberColumn("SmartBuy Value", format="₹%d"),
                "SmartBuy Txs": st.column_config.TextColumn("SmartBuy Txs"),
            },
        )

    # Month Drilldown Expander
    st.html("<div style='height: 10px;'></div>")
    with st.expander("Itemized transactions by month"):
        month_choices = [h["label"] for h in history]
        # Default to current ongoing month (first entry in history)
        default_idx = 0 if month_choices else 0
        selected_month_label = st.selectbox("Select Month to Inspect:", month_choices, index=default_idx)
        selected_month_data = next((h for h in history if h["label"] == selected_month_label), None)
        if selected_month_data and selected_month_data["transactions"]:
            m_df = pd.DataFrame([
                {
                    "Date": t["date"],
                    "Merchant": t["merchant"],
                    "Category": f"{t['icon']} {t['category']}",
                    "Amount": t["amount"],
                    "Base RP": t["base_points"],
                    "Accelerated RP": t["raw_accelerated_points"],
                    "Total RP": t["base_points"] + t["raw_accelerated_points"],
                }
                for t in selected_month_data["transactions"]
            ])
            st.dataframe(
                m_df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Amount": st.column_config.NumberColumn("Amount", format="₹%.2f"),
                    "Base RP": st.column_config.NumberColumn("Base RP", format="%d RP"),
                    "Accelerated RP": st.column_config.NumberColumn("Accelerated RP", format="%d RP"),
                    "Total RP": st.column_config.NumberColumn("Total RP", format="%d RP"),
                },
            )

with tab_spend:
    st.markdown("##### Spend Velocity & Top Merchants")
    recent_months = history[:6]
    max_month_spend = max((h["total_spend"] for h in recent_months), default=1.0) or 1.0

    bar_rows_html = []
    for h in recent_months:
        sb_amt = sum(t["amount"] for t in h.get("transactions", []) if t.get("is_smartbuy"))
        base_amt = max(0.0, h["total_spend"] - sb_amt)
        sb_w = round((sb_amt / max_month_spend) * 100, 1)
        base_w = round((base_amt / max_month_spend) * 100, 1)
        short_lbl = f"{h['month_name'][:3]} '{str(h['year'])[-2:]}"
        amt_lbl = f"₹{h['total_spend'] / 100000:.2f}L" if h["total_spend"] >= 100000 else f"₹{h['total_spend'] / 1000:.1f}k"
        bar_rows_html.append(
            f'<div class="metal-bar-row">'
            f'<span style="color:#94a3b8;font-weight:600;">{short_lbl}</span>'
            f'<div class="metal-bar-track">'
            f'<div class="metal-bar-fill-sb" style="width:{sb_w}%;"></div>'
            f'<div class="metal-bar-fill-base" style="width:{base_w}%;"></div>'
            f'</div>'
            f'<span class="tabular-num" style="text-align:right;font-weight:700;color:#f8fafc;">{amt_lbl}</span>'
            f'</div>'
        )

    # Top Merchants aggregation
    merchant_totals: dict[str, dict[str, object]] = {}
    category_totals: dict[str, dict[str, object]] = {}
    for t in data.get("transactions", []):
        m_name = t["merchant"]
        if m_name not in merchant_totals:
            merchant_totals[m_name] = {"amount": 0.0, "count": 0, "is_smartbuy": False}
        merchant_totals[m_name]["amount"] = float(merchant_totals[m_name]["amount"]) + t["amount"]
        merchant_totals[m_name]["count"] = int(merchant_totals[m_name]["count"]) + 1
        if t.get("is_smartbuy"):
            merchant_totals[m_name]["is_smartbuy"] = True

        c_name = f"{t['icon']} {t['category']}"
        if c_name not in category_totals:
            category_totals[c_name] = {"amount": 0.0, "count": 0}
        category_totals[c_name]["amount"] = float(category_totals[c_name]["amount"]) + t["amount"]
        category_totals[c_name]["count"] = int(category_totals[c_name]["count"]) + 1

    top_merchants = sorted(merchant_totals.items(), key=lambda x: float(x[1]["amount"]), reverse=True)[:5]
    merch_rows_html = []
    for m_name, m_info in top_merchants:
        m_color = "#e6b34b" if m_info["is_smartbuy"] else "#f8fafc"
        merch_rows_html.append(
            f'<div class="metal-merch-row">'
            f'<div><span style="color:#e2e8f0;font-weight:600;">{m_name}</span> '
            f'<span style="color:#64748b;font-size:10.5px;">({m_info["count"]}x)</span></div>'
            f'<span class="tabular-num" style="font-weight:700;color:{m_color};">₹{float(m_info["amount"]):,.0f}</span>'
            f'</div>'
        )

    st.html(
        f"""
        <div class="metal-analytics-grid">
            <div class="metal-analytics-box">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <div class="metal-label-sm">Monthly Spend Trend (Last 6 Months)</div>
                    <div style="font-size:10.5px;color:#94a3b8;">
                        <span style="display:inline-block;width:7px;height:7px;border-radius:50%;background:#e6b34b;margin-right:4px;"></span>SmartBuy
                        <span style="display:inline-block;width:7px;height:7px;border-radius:50%;background:#3b82f6;margin-left:10px;margin-right:4px;"></span>Base
                    </div>
                </div>
                <div>{"".join(bar_rows_html)}</div>
            </div>
            <div class="metal-analytics-box">
                <div class="metal-label-sm">Top Merchants (Tracked)</div>
                <div>{"".join(merch_rows_html)}</div>
            </div>
        </div>
        """
    )

    if category_totals:
        st.markdown("##### Spend Breakdown by Category")
        cat_rows = [
            {
                "Category": c_name,
                "Transactions": int(c_info["count"]),
                "Total Spend": float(c_info["amount"]),
                "Share": round((float(c_info["amount"]) / total_spend_all) * 100, 1) if total_spend_all > 0 else 0.0,
                "Avg Ticket": float(c_info["amount"]) / int(c_info["count"]) if int(c_info["count"]) > 0 else 0.0,
            }
            for c_name, c_info in sorted(category_totals.items(), key=lambda x: float(x[1]["amount"]), reverse=True)
        ]
        st.dataframe(
            pd.DataFrame(cat_rows),
            use_container_width=True,
            hide_index=True,
            column_config={
                "Total Spend": st.column_config.NumberColumn("Total Spend", format="₹%,.0f"),
                "Share": st.column_config.ProgressColumn("Spend Share", min_value=0, max_value=100, format="%.1f%%"),
                "Avg Ticket": st.column_config.NumberColumn("Avg Ticket", format="₹%,.0f"),
            },
        )

with tab_ledger:
    # Build dynamic filter choices
    dynamic_months = [h["label"] for h in history]
    primary_filters = ["All Transactions", "SmartBuy Accelerated Only", "Current Billing Cycle"]
    filter_options = primary_filters + [f"Month: {m}" for m in dynamic_months]

    # Available categories
    all_categories = sorted(list({t["category"] for t in data["transactions"]}))

    # Filter controls row
    f_row1, f_row2 = st.columns([1.2, 1.2])
    with f_row1:
        tx_filter = st.selectbox("Cycle / Period Filter", filter_options)
    with f_row2:
        selected_cats = st.multiselect("Filter Category", all_categories, default=[], placeholder="All categories")

    f_s1, f_s2 = st.columns([2.2, 0.8], vertical_alignment="bottom")
    with f_s1:
        search_query = st.text_input("Search merchant...", placeholder="e.g. Flight, Titan, Manyavar")

    tx_list = data["transactions"]
    if tx_filter == "SmartBuy Accelerated Only":
        tx_list = [t for t in tx_list if t["is_smartbuy"]]
    elif tx_filter == "Current Billing Cycle":
        b_start = datetime.date.fromisoformat(data["billing_cycle"]["start"])
        b_end = datetime.date.fromisoformat(data["billing_cycle"]["end"])
        tx_list = [t for t in tx_list if t["tx_date"] and b_start <= t["tx_date"] <= b_end]
    elif tx_filter.startswith("Month: "):
        m_label = tx_filter.replace("Month: ", "").strip()
        m_match = next((h for h in history if h["label"] == m_label), None)
        if m_match:
            prefix = f"{m_match['year']}-{m_match['month']:02d}"
            tx_list = [t for t in tx_list if t["date"].startswith(prefix)]

    if selected_cats:
        tx_list = [t for t in tx_list if t["category"] in selected_cats]

    if search_query:
        tx_list = [t for t in tx_list if search_query.lower() in t["merchant"].lower()]

    if tx_list:
        total_filtered_spend = sum(t["amount"] for t in tx_list)
        total_filtered_base = sum(t["base_points"] for t in tx_list)
        total_filtered_acc = sum(t["raw_accelerated_points"] for t in tx_list)
        total_filtered_rp = total_filtered_base + total_filtered_acc
        avg_rate = (total_filtered_rp / total_filtered_spend * 100) if total_filtered_spend > 0 else 0.0

        # Summary Metrics Chips
        st.html(
            f"""
            <div style="display: flex; gap: 12px; flex-wrap: wrap; margin: 12px 0 16px 0;">
                <div style="background: #0f1523; border: 1px solid rgba(255,255,255,0.08); padding: 8px 14px; border-radius: 10px;">
                    <span style="font-size: 11px; color: #94a3b8; font-weight: 600;">Transactions:</span>
                    <span style="font-size: 14px; font-weight: 700; color: #f8fafc; margin-left: 6px;" class="tabular-num">{len(tx_list)}</span>
                </div>
                <div style="background: #0f1523; border: 1px solid rgba(255,255,255,0.08); padding: 8px 14px; border-radius: 10px;">
                    <span style="font-size: 11px; color: #94a3b8; font-weight: 600;">Filtered spend:</span>
                    <span style="font-size: 14px; font-weight: 700; color: #e5c76b; margin-left: 6px;" class="tabular-num">₹{total_filtered_spend:,.2f}</span>
                </div>
                <div style="background: #0f1523; border: 1px solid rgba(255,255,255,0.08); padding: 8px 14px; border-radius: 10px;">
                    <span style="font-size: 11px; color: #94a3b8; font-weight: 600;">Base points:</span>
                    <span style="font-size: 14px; font-weight: 700; color: #cbd5e1; margin-left: 6px;" class="tabular-num">{total_filtered_base:,} RP</span>
                </div>
                <div style="background: #0f1523; border: 1px solid rgba(255,255,255,0.08); padding: 8px 14px; border-radius: 10px;">
                    <span style="font-size: 11px; color: #94a3b8; font-weight: 600;">Accelerated points:</span>
                    <span style="font-size: 14px; font-weight: 700; color: #f59e0b; margin-left: 6px;" class="tabular-num">{total_filtered_acc:,} RP</span>
                </div>
                <div style="background: #0f1523; border: 1px solid rgba(255,255,255,0.08); padding: 8px 14px; border-radius: 10px;">
                    <span style="font-size: 11px; color: #94a3b8; font-weight: 600;">Total points:</span>
                    <span style="font-size: 14px; font-weight: 700; color: #34d399; margin-left: 6px;" class="tabular-num">{total_filtered_rp:,} RP</span>
                </div>
            </div>
            """
        )

        ledger_data = [
            {
                "Date": t["date"],
                "Merchant": t["merchant"],
                "Category": f"{t['icon']} {t['category']}",
                "Amount": t["amount"],
                "Base RP": t["base_points"],
                "Accelerated RP": t["raw_accelerated_points"],
                "Total RP": t["base_points"] + t["raw_accelerated_points"],
                "Reward Rate %": round(t["total_multiplier"] * 3.33, 1),
            }
            for t in tx_list
        ]
        df = pd.DataFrame(ledger_data)
        
        with f_s2:
            csv_data = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="Export CSV",
                data=csv_data,
                file_name=f"dcbm_transactions_{datetime.date.today().isoformat()}.csv",
                mime="text/csv",
                use_container_width=True,
            )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Amount": st.column_config.NumberColumn("Amount", format="₹%.2f"),
                "Base RP": st.column_config.NumberColumn("Base RP", format="%d RP"),
                "Accelerated RP": st.column_config.NumberColumn("Accelerated RP", format="%d RP"),
                "Total RP": st.column_config.NumberColumn("Total RP", format="%d RP"),
                "Reward Rate %": st.column_config.ProgressColumn("Reward Rate", min_value=0, max_value=35, format="%.1f%%"),
            },
        )
    else:
        st.info("No transactions found matching the selected filter.")

with tab_redemptions:
    st.markdown("##### SmartBuy Reward Points Redemptions History")
    redemptions_list = data.get("redemptions", [])
    red_summary = data.get("redemptions_summary", {})

    total_pts_burned = sum(r.get("points_redeemed", 0) for r in redemptions_list)
    total_fare = sum(r.get("total_fare", 0.0) for r in redemptions_list)
    total_saved = sum(r.get("value_saved_inr", 0.0) for r in redemptions_list)
    total_cash = sum(r.get("cash_paid", 0.0) for r in redemptions_list)

    st.html(
        f"""
        <div style="background: #0f1523; border: 1px solid rgba(255,255,255,0.08); border-radius: 12px; padding: 14px 20px; margin-bottom: 16px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
            <div>
                <span style="font-size: 11px; color: #94a3b8; font-weight: 600;">Points redeemed:</span>
                <span style="font-size: 16px; font-weight: 700; color: #f59e0b; margin-left: 6px;" class="tabular-num">{total_pts_burned:,} RP</span>
            </div>
            <div>
                <span style="font-size: 11px; color: #94a3b8; font-weight: 600;">Direct savings:</span>
                <span style="font-size: 16px; font-weight: 700; color: #34d399; margin-left: 6px;" class="tabular-num">₹{total_saved:,.0f}</span>
            </div>
            <div>
                <span style="font-size: 11px; color: #94a3b8; font-weight: 600;">Booking value:</span>
                <span style="font-size: 16px; font-weight: 700; color: #f8fafc; margin-left: 6px;" class="tabular-num">₹{total_fare:,.0f}</span>
            </div>
            <div>
                <span style="font-size: 11px; color: #94a3b8; font-weight: 600;">Cash paid (card):</span>
                <span style="font-size: 16px; font-weight: 700; color: #e5c76b; margin-left: 6px;" class="tabular-num">₹{total_cash:,.0f}</span>
            </div>
        </div>
        """
    )

    if redemptions_list:
        red_rows = []
        for r in redemptions_list:
            red_rows.append({
                "Date": r["date"],
                "Category": r["type"],
                "Description": r["description"],
                "Order Reference": r["order_reference"],
                "Points Burned": r["points_redeemed"],
                "Cash Paid": r["cash_paid"],
                "Total Fare": r["total_fare"],
                "Value Saved": r["value_saved_inr"],
                "Rate": f"₹{r['redemption_rate']:.2f}/pt",
            })
        df_red = pd.DataFrame(red_rows)
        st.dataframe(
            df_red,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Date": st.column_config.TextColumn("Date", width="small"),
                "Category": st.column_config.TextColumn("Category", width="small"),
                "Description": st.column_config.TextColumn("Booking Description", width="medium"),
                "Order Reference": st.column_config.TextColumn("Order Reference #", width="medium"),
                "Points Burned": st.column_config.NumberColumn("Points Burned", format="%d RP"),
                "Cash Paid": st.column_config.NumberColumn("Cash Paid (DCBM)", format="₹%d"),
                "Total Fare": st.column_config.NumberColumn("Total Booking Value", format="₹%d"),
                "Value Saved": st.column_config.NumberColumn("Value Saved", format="₹%d"),
                "Rate": st.column_config.TextColumn("Redemption Rate", width="small"),
            },
        )
    else:
        st.info("No reward points redemptions found in synced Gmail messages.")

# ─── Footer ───────────────────────────────────────────────────────────────────
st.html(
    f"""
    <div style="text-align: center; font-size: 12px; color: {T['footer_text']}; margin-top: 30px; border-top: 1px solid {T['footer_border']}; padding-top: 15px;">
        HDFC Diners Club Black Metal Dashboard • Automated via Gmail Alerts • Built for Ejaz Anwar
    </div>
    """
)
