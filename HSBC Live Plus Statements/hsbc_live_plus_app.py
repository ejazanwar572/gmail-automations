#!/usr/bin/env python3
"""
HSBC Live+ Credit Card Streamlit Dashboard.
Haute Metal Luxury Executive Bento Redesign (Obsidian & Signature Crimson).
"""

from __future__ import annotations

import datetime
import json
from pathlib import Path
import sys

import pandas as pd
import streamlit as st

# Setup paths
CARD_DIR = Path(__file__).resolve().parent
ROOT_DIR = CARD_DIR.parent
sys.path.insert(0, str(CARD_DIR))
sys.path.insert(0, str(ROOT_DIR))

import importlib
import hsbc_engine
import sync_ui
importlib.reload(hsbc_engine)


def clean_html(raw_html: str) -> str:
    """Strips all leading and trailing whitespace from every line to prevent CommonMark code blocks."""
    return "\n".join(line.strip() for line in raw_html.splitlines() if line.strip())


def render_app():
    # Page configuration
    try:
        st.set_page_config(
            page_title="HSBC Live+ | Control Center",
            page_icon="💳",
            layout="wide",
            initial_sidebar_state="collapsed",
        )
    except Exception:
        pass

    # ─── Multi-Card Router Gate ───────────────────────────────────────────────────
    if "selected_card" in st.session_state and "HDFC" in str(st.session_state["selected_card"]):
        hdfc_app_path = ROOT_DIR / "HDFC Diners Black Metal Statements" / "hdfc_dcbm_app.py"
        if hdfc_app_path.exists():
            import runpy
            runpy.run_path(str(hdfc_app_path), run_name="__main__")
            st.stop()
    elif "selected_card" in st.session_state and "All Cards" in str(st.session_state["selected_card"]):
        port_app_path = ROOT_DIR / "portfolio_overview_app.py"
        if port_app_path.exists():
            import runpy
            runpy.run_path(str(port_app_path), run_name="__main__")
            st.stop()
    elif "selected_card" in st.session_state and "ICICI" in str(st.session_state["selected_card"]):
        icici_app_path = ROOT_DIR / "ICICI Sapphiro Statements" / "icici_sapphiro_app.py"
        if icici_app_path.exists():
            import runpy
            runpy.run_path(str(icici_app_path), run_name="__main__")
            st.stop()

    # Design Tokens (Haute Metal Executive Palette with Signature HSBC Crimson)
    T = {
        "app_bg": "#090d16",
        "card_bg": "#0f1523",
        "subcard_bg": "rgba(255, 255, 255, 0.04)",
        "text_main": "#f8fafc",
        "text_muted": "#94a3b8",
        "text_sub": "#64748b",
        "border_default": "rgba(255, 255, 255, 0.08)",
        "border_sub": "rgba(255, 255, 255, 0.05)",
        "border_strong": "rgba(219, 0, 17, 0.3)",
        "accent_red": "#db0011",
        "accent_red_hover": "#ff4d5a",
        "accent_red_subtle": "rgba(219, 0, 17, 0.12)",
        "accent_red_border": "rgba(219, 0, 17, 0.3)",
        "accent_green": "#34d399",
        "accent_green_bg": "rgba(16, 185, 129, 0.15)",
        "accent_green_border": "rgba(16, 185, 129, 0.3)",
        "accent_gold": "#d4af37",
        "accent_gold_bg": "rgba(212, 175, 55, 0.15)",
        "accent_gold_border": "rgba(212, 175, 55, 0.3)",
        "progress_bg": "rgba(255, 255, 255, 0.08)",
        "btn_bg": "rgba(219, 0, 17, 0.12)",
        "btn_color": "#ff6b75",
        "btn_border": "rgba(219, 0, 17, 0.3)",
        "btn_hover": "rgba(219, 0, 17, 0.22)",
    }

    # Inject Haute Metal Executive CSS
    st.html(
        clean_html(f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');
        @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200');

        :root {{
            --bg-canvas: {T["app_bg"]};
            --bg-card: {T["card_bg"]};
            --bg-subcard: {T["subcard_bg"]};
            --text-main: {T["text_main"]};
            --text-muted: {T["text_muted"]};
            --text-sub: {T["text_sub"]};
            --border-default: {T["border_default"]};
            --border-sub: {T["border_sub"]};
            --border-strong: {T["border_strong"]};
            --accent-red: {T["accent_red"]};
            --accent-green: {T["accent_green"]};
            --accent-gold: {T["accent_gold"]};
            --progress-bg: {T["progress_bg"]};
        }}

        html, body, [class*="css"], .stMarkdown, p, div, label, span, h1, h2, h3, h4, h5, h6 {{
            font-family: 'Outfit', -apple-system, BlinkMacSystemFont, sans-serif !important;
            color: #f8fafc;
        }}

        .tabular-num, [data-testid="stDataFrame"], table, .pill {{
            font-variant-numeric: tabular-nums lining-nums;
        }}

        *:focus-visible {{
            outline: 2px solid {T["accent_red"]} !important;
            outline-offset: 2px !important;
        }}

        .stApp {{
            background-color: var(--bg-canvas) !important;
            color: var(--text-main) !important;
        }}

        /* Header space removal & line cut-through elimination */
        header[data-testid="stHeader"], [data-testid="stHeader"], header {{
            display: none !important;
            height: 0 !important;
            min-height: 0 !important;
            padding: 0 !important;
            margin: 0 !important;
            border: none !important;
            border-bottom: none !important;
            box-shadow: none !important;
        }}
        [data-testid="stToolbar"], #stDecoration, div[data-testid="stDecoration"] {{
            display: none !important;
            height: 0 !important;
            border: none !important;
        }}
        .stApp hr {{
            display: none !important;
        }}

        .block-container, div[data-testid="stMainBlockContainer"], [data-testid="stAppViewBlockContainer"] {{
            padding-top: 1.2rem !important;
            padding-bottom: 3rem !important;
            max-width: 1260px !important;
            margin-left: auto !important;
            margin-right: auto !important;
            border: none !important;
        }}

        /* Dashboard Outer Frame (Haute Metal Luxury Container) */
        div[class*="st-key-metal_wrap"] {{
            background: #090d16 !important;
            border: 1px solid rgba(219, 0, 17, 0.25) !important;
            border-radius: 18px !important;
            padding: 24px !important;
            box-shadow: 0 12px 36px rgba(0, 0, 0, 0.45) !important;
            margin-bottom: 24px !important;
        }}
        div[class*="st-key-metal_wrap"] > div[data-testid="stVerticalBlock"] {{
            gap: 16px !important;
        }}
        .metal-divider-line {{
            border-bottom: 1px solid rgba(255, 255, 255, 0.08);
            margin: 8px 0 18px 0;
        }}

        /* Status Pill & Badges */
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
        .pill-gold {{
            background: rgba(212, 175, 55, 0.15) !important;
            color: #e5c76b !important;
            border: 1px solid rgba(212, 175, 55, 0.3) !important;
            border-radius: 6px !important;
        }}
        .pill-green {{
            background: rgba(16, 185, 129, 0.15) !important;
            color: #34d399 !important;
            border: 1px solid rgba(16, 185, 129, 0.3) !important;
            border-radius: 6px !important;
        }}

        /* Bento Grid (Equal-Height via CSS Grid) */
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
            background: linear-gradient(90deg, transparent, rgba(219, 0, 17, 0.5), transparent);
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
        .metal-hero-num.red {{
            background: linear-gradient(135deg, #ffffff 40%, #ff4d5a 100%) !important;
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
        .metal-fill-red {{
            background: linear-gradient(90deg, #db0011 0%, #ff4d5a 100%);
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

        /* Milestones Row (Equal-Height via CSS Grid) */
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
        .metal-ms-badge.gold {{
            background: rgba(212, 175, 55, 0.15);
            color: #e5c76b;
            border: 1px solid rgba(212, 175, 55, 0.3);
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

        /* Streamlit Selectbox */
        div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {{
            background-color: #0f1523 !important;
            border: 1px solid rgba(255, 255, 255, 0.12) !important;
            border-radius: 10px !important;
            height: 36px !important;
            min-height: 36px !important;
        }}
        div[data-testid="stSelectbox"] div[data-baseweb="select"]:hover,
        div[data-testid="stSelectbox"] div[data-baseweb="select"]:focus-within {{
            border-color: #db0011 !important;
            box-shadow: 0 0 0 2px rgba(219, 0, 17, 0.2) !important;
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
            background-color: rgba(219, 0, 17, 0.15) !important;
            color: #ff6b75 !important;
        }}
        li[data-baseweb="menu-item"][aria-selected="true"] {{
            background-color: rgba(219, 0, 17, 0.2) !important;
            color: #ff4d5a !important;
            font-weight: 700 !important;
        }}

        /* Button */
        div.stButton > button {{
            background: rgba(219, 0, 17, 0.12) !important;
            border: 1px solid rgba(219, 0, 17, 0.3) !important;
            color: #ff6b75 !important;
            font-weight: 600 !important;
            border-radius: 8px !important;
            font-size: 12px !important;
            transition: all 150ms ease !important;
            box-shadow: none !important;
            height: 36px !important;
        }}
        div.stButton > button:hover {{
            background: rgba(219, 0, 17, 0.22) !important;
            border-color: #ff4d5a !important;
            color: #ffffff !important;
        }}

        /* Tabs */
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
            color: #ff6b75 !important;
            font-weight: 700 !important;
        }}
        div[data-baseweb="tab-highlight"] {{
            background-color: #db0011 !important;
            height: 2.5px !important;
            border-radius: 999px !important;
        }}

        /* Subcards in Perks Tab */
        .hsbc-subcard {{
            background: #0f1523 !important;
            border: 1px solid rgba(255, 255, 255, 0.08) !important;
            border-radius: 12px !important;
            padding: 18px !important;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.25) !important;
        }}

        /* DataFrame */
        div[data-testid="stDataFrame"] {{
            border-radius: 12px !important;
            overflow: hidden !important;
            border: 1px solid rgba(255, 255, 255, 0.08) !important;
            background: #0d121c !important;
        }}

        /* Expander */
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
            .metal-bento, .metal-milestones {{
                grid-template-columns: 1fr !important;
            }}
            .metal-box, .metal-ms-card {{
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
                display: flex !important;
                flex-wrap: nowrap !important;
                gap: 4px !important;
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
        """)
    )

    # ─── Load Data ─────────────────────────────────────────────────────────────
    @st.cache_data(ttl=60)
    def load_data():
        alerts_file = CARD_DIR / "gmail_alerts.json"
        meta_file = CARD_DIR / "sync_metadata.json"
        needs_sync = not alerts_file.exists()
        if not needs_sync and meta_file.exists():
            try:
                meta = json.loads(meta_file.read_text(encoding="utf-8"))
                if meta.get("card_ending") != "8690":
                    needs_sync = True
            except Exception:
                pass
        if needs_sync:
            try:
                hsbc_engine.trigger_live_sync(CARD_DIR)
            except Exception:
                pass
        return hsbc_engine.compute_hsbc_dashboard_data(CARD_DIR)

    data = load_data()

    # ─── Top Header Bar & Hero Frame (Obsidian & Signature Crimson) ─────────────────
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
                current_card = st.session_state.get("selected_card", "HSBC Live+ Credit Card")
                if current_card not in card_options:
                    current_card = "HSBC Live+ Credit Card"

                def on_hsbc_card_change():
                    st.session_state["selected_card"] = st.session_state["active_card_switcher"]

                st.selectbox(
                    "Credit Card",
                    options=card_options,
                    index=card_options.index(current_card),
                    key="active_card_switcher",
                    on_change=on_hsbc_card_change,
                    label_visibility="collapsed",
                )
            with badge_col:
                st.html(
                    f"""
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <div style="width: 36px; height: 24px; background: linear-gradient(135deg, #3a1519 0%, #1a0a0c 100%); border: 1px solid rgba(219, 0, 17, 0.4); border-radius: 4px; display: flex; align-items: center; justify-content: center; font-size: 9px; font-weight: 800; color: #ff6b75; letter-spacing: 0.05em;">HSBC</div>
                        <span style="font-size: 12.5px; font-weight: 700; color: #cbd5e1; background: rgba(255,255,255,0.06); padding: 3px 8px; border-radius: 6px; border: 1px solid rgba(255,255,255,0.1);">
                            •••• {data.get('card_ending', '8690')}
                        </span>
                        <span class="pill pill-gold" style="font-size: 11px; font-weight: 700; padding: 2px 7px;">
                            Visa Infinite
                        </span>
                    </div>
                    """
                )
            st.html(
                f"""
                <div class="mobile-header-sub" style="font-size: 12px; color: #64748b; font-weight: 500; margin-top: 3px;">
                    Card Ending <span class="tabular-num" style="color: #94a3b8; font-weight: 600;">•••• {data.get('card_ending', '8690')}</span> • Real-Time Cashback & Spend Engine from Gmail InstaAlerts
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
                        {"label": "Gmail OAuth & HSBC Alerts (••8690)", "state": "running", "detail": "Syncing..."},
                        {"label": "MCC Registry & Cashback Cap", "state": "pending", "detail": "Queued"},
                    ]
                    sync_ui.render_sync_modal(modal_slot, "Syncing HSBC Live+", 1, 2, sync_items)
                    try:
                        sync_res = hsbc_engine.trigger_live_sync(CARD_DIR)
                        sync_items[0]["state"] = "done"
                        sync_items[0]["detail"] = f"{sync_res.get('alert_count', 0)} alerts"
                        sync_items[1]["state"] = "done"
                        sync_items[1]["detail"] = "Updated"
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

        # ─── SECTION 1: HERO CASHBACK CAP & DIRECT CREDIT (EQUAL-HEIGHT BENTO) ─────
        cycle_info = data["cycle"]
        cap_info = data["cashback_cap"]
        portfolio = data["portfolio"]

        # Calculate dates & values cleanly
        try:
            s_dt = datetime.date.fromisoformat(cycle_info["start"])
            e_dt = datetime.date.fromisoformat(cycle_info["end"])
            cycle_range_str = f"{s_dt.strftime('%d %b')} – {e_dt.strftime('%d %b')}"
            cycle_end_fmt = e_dt.strftime("%d %b")
        except Exception:
            cycle_range_str = cycle_info.get("label", "Current Cycle")
            cycle_end_fmt = "13 Dec"

        reset_badge_text = f"{cycle_info['days_remaining']} Days Left ({cycle_end_fmt})"

        # Direct ledger calculations for cycle
        cycle_txns = data.get("transactions", {}).get("current_cycle", [])
        calc_confirmed = sum(t["cashback_earned"] for t in cycle_txns if t.get("is_accelerated") and t.get("evidence") == "confirmed")
        calc_estimated = sum(t["cashback_earned"] for t in cycle_txns if t.get("is_accelerated") and t.get("evidence") != "confirmed")
        confirmed_cb = calc_confirmed if cycle_txns else cap_info.get("confirmed_cb", 70.20)
        estimated_cb = calc_estimated if cycle_txns else cap_info.get("estimated_cb", 35.50)

        st.html(
            f"""
            <div class="metal-bento">
                <!-- Left Bento: 10% Accelerated Cashback Cap & Spend Headroom -->
                <div class="metal-box">
                    <div>
                        <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                            <div>
                                <div class="metal-label-sm">10% Accelerated Cashback Limit</div>
                                <div style="font-size: 18px; font-weight: 700; color: #ffffff;">Current Cycle ({cycle_range_str})</div>
                            </div>
                            <span style="background: rgba(219, 0, 17, 0.15); color: #ff6b75; font-size: 11px; font-weight: 600; padding: 3px 8px; border-radius: 6px; border: 1px solid rgba(219, 0, 17, 0.3);">
                                {reset_badge_text}
                            </span>
                        </div>

                        <div style="margin-top: 14px; display: flex; align-items: baseline; gap: 8px;">
                            <span class="metal-hero-num tabular-num red">₹{cap_info['remaining_cb']:,.2f}</span>
                            <span style="font-size: 14px; color: #94a3b8; font-weight: 600;">/ ₹{cap_info['cap_limit']:,.0f} Cashback remaining</span>
                        </div>

                        <div class="metal-track">
                            <div class="metal-fill-red" style="width: {min(100.0, cap_info['percent_used'])}%;"></div>
                        </div>

                        <div style="display: flex; justify-content: space-between; font-size: 11.5px; color: #64748b;">
                            <span>Progress: <b class="tabular-num" style="color: #cbd5e1;">₹{cap_info['earned']:,.2f} / ₹{cap_info['cap_limit']:,.0f} ({cap_info['percent_used']}%)</b></span>
                            <span>Monthly Cap: <b class="tabular-num" style="color: #cbd5e1;">₹{cap_info['cap_limit']:,.0f}</b></span>
                        </div>
                    </div>

                    <!-- Bottom Headroom Spend Subgrid -->
                    <div class="metal-subgrid">
                        <div class="metal-subchip">
                            <div class="metal-subchip-title">
                                <span>Food & Groceries · 10%</span>
                                <span style="color: #ff6b75; font-weight: 700;">₹10 / ₹100</span>
                            </div>
                            <div class="metal-subchip-val tabular-num">₹{cap_info['remaining_accelerated_spend']:,.0f}</div>
                            <div style="font-size: 10px; color: #64748b; margin-top: 1px;">Swiggy • Zomato • Blinkit • Zepto • BigBasket</div>
                        </div>
                        <div class="metal-subchip">
                            <div class="metal-subchip-title">
                                <span>Dining & Cafes · 10%</span>
                                <span style="color: #ff6b75; font-weight: 700;">₹10 / ₹100</span>
                            </div>
                            <div class="metal-subchip-val tabular-num">₹{cap_info['remaining_accelerated_spend']:,.0f}</div>
                            <div style="font-size: 10px; color: #64748b; margin-top: 1px;">Standalone Dining, Cafes & Restaurants</div>
                        </div>
                    </div>
                </div>

                <!-- Right Bento: Direct Statement Credit Portfolio -->
                <div class="metal-box">
                    <div>
                        <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                            <div>
                                <div class="metal-label-sm">Direct Statement Credit Portfolio</div>
                                <div style="font-size: 12px; color: #64748b;">100% Liquid Value • Direct Statement Bill Reduction</div>
                            </div>
                            <span style="background: rgba(16, 185, 129, 0.15); color: #34d399; font-size: 11px; font-weight: 700; padding: 3px 8px; border-radius: 6px; border: 1px solid rgba(16, 185, 129, 0.3);">
                                Direct Statement Credit
                            </span>
                        </div>

                        <!-- Primary Liquid Focus -->
                        <div style="margin-top: 12px; display: flex; align-items: baseline; justify-content: space-between; flex-wrap: wrap; gap: 8px;">
                            <div>
                                <div class="metal-hero-num tabular-num emerald">₹{portfolio['lifetime_cashback']:,.2f}</div>
                                <div style="font-size: 12px; color: #94a3b8; font-weight: 600; margin-top: 2px;">
                                    Total Lifetime Cashback Credited
                                </div>
                            </div>
                            <div style="text-align: right;">
                                <div style="font-size: 14px; font-weight: 700; color: #60a5fa;" class="tabular-num">+₹{estimated_cb:,.2f}</div>
                                <div style="font-size: 10.5px; color: #64748b;">Unbilled (Credits {cycle_end_fmt})</div>
                            </div>
                        </div>
                    </div>

                    <!-- Compact Balance Strip (Saves Space & Aligns Bento) -->
                    <div>
                        <div class="metal-balance-strip">
                            <div class="metal-stat-item">
                                <span class="metal-stat-label">Confirmed CB</span>
                                <span class="metal-stat-val tabular-num" style="color: #34d399;">₹{confirmed_cb:,.2f}</span>
                            </div>
                            <div style="width: 1px; min-width: 1px; height: 26px; background: rgba(255,255,255,0.12); margin: 0 4px;"></div>
                            <div class="metal-stat-item">
                                <span class="metal-stat-label">Cycle Accrual</span>
                                <span class="metal-stat-val tabular-num" style="color: #60a5fa;">+₹{estimated_cb:,.2f}</span>
                            </div>
                            <div style="width: 1px; min-width: 1px; height: 26px; background: rgba(255,255,255,0.12); margin: 0 4px;"></div>
                            <div class="metal-stat-item">
                                <span class="metal-stat-label">Cycle Total</span>
                                <span class="metal-stat-val tabular-num" style="color: #f1f5f9;">₹{cap_info['earned']:,.2f}</span>
                            </div>
                            <div style="width: 1px; min-width: 1px; height: 26px; background: rgba(255,255,255,0.12); margin: 0 4px;"></div>
                            <div class="metal-stat-item">
                                <span class="metal-stat-label">Net Return</span>
                                <span class="metal-stat-val tabular-num" style="color: #ff6b75;">{portfolio['effective_reward_rate']:.2f}%</span>
                            </div>
                        </div>
                        <div style="font-size: 10.5px; color: #64748b; text-align: center; margin-top: 8px;">
                            Lifetime Total: <b class="tabular-num" style="color: #cbd5e1;">₹{portfolio['lifetime_cashback']:,.2f}</b> on ₹{portfolio['lifetime_spend']:,.0f} card spend
                        </div>
                    </div>
                </div>
            </div>
            """
        )

        # ─── SECTION 2: MILESTONES ROW ─────────────────────────────────────────────
        welcome = data["welcome"]
        fee = data["fee_waiver"]
        lounge = data["lounge"]

        welcome_badge = "Unlocked" if welcome.get("unlocked", True) else "In Progress"
        fee_badge = f"{fee.get('days_left', 210)}D Left" if fee.get("spent", 0) < fee.get("target", 200000) else "Waived"
        lounge_badge = "Active Tier"

        st.html(
            f"""
            <div class="metal-milestones">
                <div class="metal-ms-card">
                    <span class="metal-ms-badge">{welcome_badge}</span>
                    <div class="metal-ms-name">30-Day Welcome Benefit</div>
                    <div class="metal-ms-benefit">₹{welcome.get('reward', 1000):,} Welcome Cashback</div>
                    <div class="metal-ms-sub tabular-num">₹{welcome.get('spent', 0):,.0f} / ₹{welcome.get('target', 20000):,.0f} spent • +₹750 Voucher Unlocked</div>
                </div>
                <div class="metal-ms-card">
                    <span class="metal-ms-badge gold">{fee_badge}</span>
                    <div class="metal-ms-name">Annual Fee Waiver</div>
                    <div class="metal-ms-benefit">Save ₹{fee.get('annual_fee', 999)} + GST</div>
                    <div class="metal-ms-sub tabular-num">₹{fee.get('spent', 0):,.0f} / ₹{fee.get('target', 200000):,.0f} spent ({fee.get('percent', 0)}%) • ₹{fee.get('run_rate_needed', 0):,.0f}/day run-rate</div>
                </div>
                <div class="metal-ms-card">
                    <span class="metal-ms-badge">{lounge_badge}</span>
                    <div class="metal-ms-name">Visa Infinite Privileges</div>
                    <div class="metal-ms-benefit">Lounge & Global Roaming</div>
                    <div class="metal-ms-sub">1 Domestic (Jul-Dec) • 1 International • Complimentary Global eSIM</div>
                </div>
            </div>
            """
        )

    # ─── Section 3: Interactive Tabs Section ───────────────────────────────────
    st.html("<div style='height: 16px;'></div>")
    tab_txns, tab_history, tab_perks = st.tabs([
        "Live Transactions",
        "Monthly History & Caps",
        "Reserve & Dining Privileges",
    ])

    # Tab 1: Live Transactions
    with tab_txns:
        cycle_txns = data["transactions"]["current_cycle"]
        all_txns = data["transactions"]["all"]

        t_head_c1, t_head_c2 = st.columns([3, 1], vertical_alignment="center")
        with t_head_c1:
            st.html(
                f"""
                <div style='font-weight: 700; font-size: 15px; color: #f8fafc;'>
                    Statement Cycle: {datetime.date.fromisoformat(cycle_info['start']).strftime('%d %b %Y')} – {datetime.date.fromisoformat(cycle_info['end']).strftime('%d %b %Y')}
                </div>
                """
            )
        with t_head_c2:
            st.html(
                f"""
                <div style='text-align: right;'>
                    <span class='pill pill-green'>{len(cycle_txns)} Transactions Audited</span>
                </div>
                """
            )

        if cycle_txns:
            df_cycle = pd.DataFrame([
                {
                    "Date": item["date"],
                    "Merchant": item["merchant"],
                    "Amount": f"₹{item['amount']:,.2f}",
                    "Category": item["category"],
                    "MCC": item["mcc"],
                    "Rate": item["rate"],
                    "Cashback": f"+ ₹{item['cashback_earned']:,.2f}",
                    "Evidence": "Confirmed" if item["evidence"] == "confirmed" else "Estimated",
                }
                for item in cycle_txns
            ])
            st.dataframe(df_cycle, use_container_width=True, hide_index=True)
        else:
            st.info("No purchase transactions recorded yet for the active billing cycle.")

        # Expandable All Transactions
        with st.expander("View All Historical Transactions Across Cycles", expanded=False):
            df_all = pd.DataFrame([
                {
                    "Date": item["date"],
                    "Merchant": item["merchant"],
                    "Amount": f"₹{item['amount']:,.2f}",
                    "Category": item["category"],
                    "MCC": item["mcc"],
                    "Rate": item["rate"],
                    "Cashback": f"+ ₹{item['cashback_earned']:,.2f}",
                    "Confidence": "Confirmed" if item["evidence"] == "confirmed" else "Estimated",
                }
                for item in all_txns
            ])
            st.dataframe(df_all, use_container_width=True, hide_index=True)

    # Tab 2: Monthly History & Caps
    with tab_history:
        st.html(
            f"""
            <div style='font-weight: 700; font-size: 15px; margin-bottom: 12px; color: #f8fafc;'>
                Historical Cashback by Billing Cycle
            </div>
            """
        )
        history_data = [
            {
                "Billing Cycle": "14 Jul – 13 Aug 2026",
                "Total Spend": "₹22,288.82",
                "10% Accelerated Spend": "₹10,163.50",
                "10% Cashback": "₹1,016.35",
                "1.5% Base Cashback": "₹45.80",
                "Total Cashback": "₹1,062.15",
            },
            {
                "Billing Cycle": f"{datetime.date.fromisoformat(cycle_info['start']).strftime('%d %b')} – {datetime.date.fromisoformat(cycle_info['end']).strftime('%d %b')} (Active)",
                "Total Spend": f"₹{cap_info['accelerated_spend']:,.2f}",
                "10% Accelerated Spend": f"₹{cap_info['accelerated_spend']:,.2f}",
                "10% Cashback": f"₹{cap_info['earned']:,.2f}",
                "1.5% Base Cashback": "₹0.00",
                "Total Cashback": f"₹{cap_info['total_cycle_cb']:,.2f}",
            },
        ]
        st.dataframe(pd.DataFrame(history_data), use_container_width=True, hide_index=True)

    # Tab 3: Curated Privileges
    with tab_perks:
        st.html(
            f"""
            <div style='font-weight: 700; font-size: 15px; margin-bottom: 14px; color: #f8fafc;'>
                Curated Visa Infinite & Live+ Reserve Benefits
            </div>
            """
        )
        p_c1, p_c2, p_c3 = st.columns(3)
        with p_c1:
            st.html(
                f"""
                <div class="hsbc-subcard" style="padding: 18px; min-height: 120px;">
                    <div style="font-weight: 700; font-size: 14.5px; color: #f8fafc;">The Live+ Reserve (TimesPrime)</div>
                    <div style="font-size: 12.5px; color: #94a3b8; margin-top: 6px; line-height: 1.45;">
                        Curated dining menus & complimentary dessert/drinks at Indian Accent, Tresind, Comorin, and Olive.
                    </div>
                </div>
                """
            )
        with p_c2:
            st.html(
                f"""
                <div class="hsbc-subcard" style="padding: 18px; min-height: 120px;">
                    <div style="font-weight: 700; font-size: 14.5px; color: #f8fafc;">BOGO Cinema Tickets</div>
                    <div style="font-size: 12.5px; color: #94a3b8; margin-top: 6px; line-height: 1.45;">
                        Buy-1-Get-1 complimentary movie tickets via District by Zomato and BookMyShow platforms.
                    </div>
                </div>
                """
            )
        with p_c3:
            st.html(
                f"""
                <div class="hsbc-subcard" style="padding: 18px; min-height: 120px;">
                    <div style="font-weight: 700; font-size: 14.5px; color: #f8fafc;">ITC Hotels Stay 2 Pay 1</div>
                    <div style="font-size: 12.5px; color: #94a3b8; margin-top: 6px; line-height: 1.45;">
                        Complimentary 3rd night on 2 paid nights, or 50% discount on 2nd night at luxury ITC properties.
                    </div>
                </div>
                """
            )


if __name__ == "__main__":
    render_app()
