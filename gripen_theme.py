#!/usr/bin/env python3
"""
Shared Gripen Light-Paper + Deep-Navy Sidebar Theme & Navigation for all Streamlit pages.
"""
from __future__ import annotations

import html as html_lib
import streamlit as st


def inject_gripen_theme() -> None:
    """Inject the Gripen editorial paper-grid + navy sidebar CSS, overriding dark styles."""
    st.html(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

        html, body, .stApp, [data-testid="stAppViewContainer"] {
            background-color: #f7f3e8 !important;
            background-image:
                linear-gradient(to right, rgba(13, 24, 41, 0.045) 1px, transparent 1px),
                linear-gradient(to bottom, rgba(13, 24, 41, 0.045) 1px, transparent 1px) !important;
            background-size: 24px 24px !important;
            color: #0d1829 !important;
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        }
        [data-testid="stHeader"] {
            background: transparent !important;
        }
        .tabular-num { font-variant-numeric: tabular-nums; }
        [data-testid="stAppViewBlockContainer"] {
            max-width: 1180px !important;
            padding-top: 1.2rem !important;
            padding-bottom: 3rem !important;
        }

        /* ─── Deep Navy Left Sidebar ─────────────────────────────────────── */
        section[data-testid="stSidebar"] {
            background-color: #0d1829 !important;
            border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
        }
        section[data-testid="stSidebar"] * {
            color: #cbd5e1 !important;
        }
        section[data-testid="stSidebar"] .stButton > button {
            background: transparent !important;
            border: 1px solid transparent !important;
            color: #94a3b8 !important;
            text-align: left !important;
            justify-content: flex-start !important;
            font-size: 12.5px !important;
            font-weight: 500 !important;
            padding: 7px 10px !important;
            border-radius: 6px !important;
            box-shadow: none !important;
            width: 100% !important;
        }
        section[data-testid="stSidebar"] .stButton > button:hover {
            background: rgba(214, 168, 78, 0.10) !important;
            color: #f8fafc !important;
            border-color: rgba(214, 168, 78, 0.25) !important;
        }
        section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
            background: rgba(214, 168, 78, 0.16) !important;
            color: #f8fafc !important;
            font-weight: 600 !important;
            border-left: 2.5px solid #d6a84e !important;
        }

        /* ─── Main Container & Card Overrides (Light Paper) ──────────────── */
        div[class*="st-key-metal_wrap"], div[class*="st-key-port_wrap"] {
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            padding: 0 !important;
        }
        .metal-box, .metal-ms-card, .metal-analytics-box, .metal-card, .port-kpi {
            background: #fcfaf3 !important;
            border: 1px solid rgba(13, 24, 41, 0.13) !important;
            border-radius: 8px !important;
            box-shadow: 0 2px 8px rgba(13, 24, 41, 0.04) !important;
            color: #0d1829 !important;
        }
        .metal-ms-card {
            border-left: 3.5px solid #16805a !important;
        }
        .metal-balance-strip, .metal-telemetry-strip, .metal-sub-tile {
            background: #f3eee0 !important;
            border: 1px solid rgba(13, 24, 41, 0.10) !important;
            border-radius: 6px !important;
        }
        .metal-tele-cell {
            border-right-color: rgba(13, 24, 41, 0.10) !important;
        }
        .metal-divider-line {
            background: rgba(13, 24, 41, 0.10) !important;
            margin: 14px 0 !important;
        }

        /* Typography Contrast Overrides on Light Paper */
        .metal-label-sm, .metal-stat-label, .metal-tele-lbl, .port-kpi-lbl, .metal-ms-name, .metal-ms-sub {
            color: #475569 !important;
        }
        .metal-hero-num, .metal-ms-benefit, .metal-stat-val, .metal-tele-val, .port-kpi-val {
            color: #0d1829 !important;
        }
        .metal-hero-num.gold, .metal-tele-val.gold, .port-kpi-val.gold {
            color: #9a6416 !important;
        }
        .metal-hero-num.emerald, .metal-tele-val.emerald, .port-kpi-val.green {
            color: #126b4b !important;
        }
        .metal-hero-num.crimson { color: #b91c1c !important; }
        .metal-hero-num.sapphire { color: #1d4ed8 !important; }

        /* Force inline light text inside custom HTML cards to dark ink */
        div[class*="st-key-metal_wrap"] [style*="color: #ffffff"],
        div[class*="st-key-metal_wrap"] [style*="color: #f8fafc"],
        div[class*="st-key-metal_wrap"] [style*="color: #f1f5f9"],
        div[class*="st-key-metal_wrap"] [style*="color: #e2e8f0"],
        div[class*="st-key-metal_wrap"] [style*="color: #cbd5e1"] {
            color: #0d1829 !important;
        }
        div[class*="st-key-metal_wrap"] [style*="color: #94a3b8"],
        div[class*="st-key-metal_wrap"] [style*="color: #64748b"] {
            color: #475569 !important;
        }
        div[class*="st-key-metal_wrap"] [style*="color: #e6b34b"],
        div[class*="st-key-metal_wrap"] [style*="color: #d4af37"],
        div[class*="st-key-metal_wrap"] [style*="color: #fbbf24"] {
            color: #9a6416 !important;
        }
        div[class*="st-key-metal_wrap"] [style*="color: #34d399"],
        div[class*="st-key-metal_wrap"] [style*="color: #10b981"] {
            color: #126b4b !important;
        }
        div[class*="st-key-metal_wrap"] [style*="color: #60a5fa"],
        div[class*="st-key-metal_wrap"] [style*="color: #93c5fd"] {
            color: #1d4ed8 !important;
        }

        /* Progress tracks & pills on light canvas */
        .metal-progress-track, .metal-bar-track, .port-prog {
            background: rgba(13, 24, 41, 0.10) !important;
        }
        .metal-ms-badge, .pill-green, .metal-pill-emerald, .pb-live {
            background: rgba(22, 128, 90, 0.12) !important;
            color: #126b4b !important;
            border: 1px solid rgba(22, 128, 90, 0.30) !important;
        }
        .pill-gold, .metal-pill-gold, .pb-warn {
            background: rgba(201, 138, 44, 0.14) !important;
            color: #8a5810 !important;
            border: 1px solid rgba(201, 138, 44, 0.35) !important;
        }
        .metal-pill-sapphire, .pb-inbox {
            background: rgba(29, 78, 216, 0.10) !important;
            color: #1d4ed8 !important;
            border: 1px solid rgba(29, 78, 216, 0.25) !important;
        }
        .metal-pill-crimson {
            background: rgba(185, 28, 28, 0.10) !important;
            color: #b91c1c !important;
            border: 1px solid rgba(185, 28, 28, 0.28) !important;
        }
        .pb-ltf {
            background: #efe9d8 !important;
            color: #475569 !important;
            border: 1px solid rgba(13, 24, 41, 0.14) !important;
        }

        /* Primary Gold Buttons (Gripen style) */
        .stApp div.stButton > button, .stApp div[data-testid="stDownloadButton"] > button {
            background: #c99c4c !important;
            color: #0d1829 !important;
            border: 1px solid rgba(13, 24, 41, 0.16) !important;
            border-radius: 6px !important;
            font-weight: 700 !important;
            font-size: 12.5px !important;
            box-shadow: 0 1px 3px rgba(13, 24, 41, 0.08) !important;
        }
        .stApp div.stButton > button:hover, .stApp div[data-testid="stDownloadButton"] > button:hover {
            background: #b8893a !important;
            color: #0d1829 !important;
        }

        /* Tabs, Selectboxes, Inputs & Dataframes on Light Paper */
        div[data-baseweb="tab-list"] {
            border-bottom: 1px solid rgba(13, 24, 41, 0.12) !important;
        }
        button[data-baseweb="tab"] {
            color: #475569 !important;
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            color: #0d1829 !important;
            font-weight: 700 !important;
        }
        div[data-baseweb="tab-highlight"] {
            background-color: #c99c4c !important;
        }
        div[data-testid="stSelectbox"] > div > div,
        .stTextInput input, .stNumberInput input,
        div[data-baseweb="select"] > div {
            background-color: #fcfaf3 !important;
            color: #0d1829 !important;
            border: 1px solid rgba(13, 24, 41, 0.16) !important;
            border-radius: 6px !important;
        }
        div[data-testid="stSelectbox"] span, div[data-testid="stSelectbox"] svg {
            color: #0d1829 !important;
            fill: #0d1829 !important;
        }
        div[data-testid="stDataFrame"] {
            background: #fcfaf3 !important;
            border: 1px solid rgba(13, 24, 41, 0.12) !important;
            border-radius: 8px !important;
        }
        .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4, .stMarkdown h5, .stMarkdown p, label {
            color: #0d1829 !important;
        }
        details[data-testid="stExpander"] {
            background: #fcfaf3 !important;
            border: 1px solid rgba(13, 24, 41, 0.12) !important;
            border-radius: 8px !important;
        }
        details[data-testid="stExpander"] summary, details[data-testid="stExpander"] summary * {
            color: #0d1829 !important;
        }

        /* Joined Gripen Telemetry Strip */
        .gripen-joined {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            background: #fcfaf3;
            border: 1px solid rgba(13, 24, 41, 0.13);
            border-radius: 8px;
            overflow: hidden;
            margin: 12px 0 18px 0;
        }
        .gripen-jcell {
            padding: 12px 14px;
            border-right: 1px solid rgba(13, 24, 41, 0.09);
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            gap: 6px;
        }
        .gripen-jcell:last-child { border-right: none; }
        .gripen-jtop { display: flex; justify-content: space-between; align-items: baseline; }
        .gripen-jlbl { font-size: 10px; font-weight: 700; letter-spacing: 0.07em; color: #64748b; text-transform: uppercase; }
        .gripen-jval { font-size: 18px; font-weight: 800; color: #0d1829; font-variant-numeric: tabular-nums; }
        .gripen-jsub { font-size: 10.5px; color: #64748b; font-variant-numeric: tabular-nums; }

        /* Gripen Column Table */
        .port-table-wrap {
            overflow-x: auto;
            border: 1px solid rgba(13, 24, 41, 0.14);
            border-radius: 8px;
            background: #fcfaf3;
        }
        table.port-table {
            width: 100%;
            border-collapse: collapse;
            min-width: 960px;
            font-size: 12.5px;
        }
        table.port-table th {
            text-align: left;
            font-size: 10px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #475569;
            background: #efe9d8;
            padding: 11px 14px;
            border-bottom: 1px solid rgba(13, 24, 41, 0.12);
            white-space: nowrap;
        }
        table.port-table td {
            padding: 12px 14px;
            border-bottom: 1px solid rgba(13, 24, 41, 0.08);
            vertical-align: middle;
            color: #0d1829;
        }
        table.port-table tr:last-child td { border-bottom: none; }
        table.port-table tr:hover td { background: rgba(201, 156, 76, 0.06); }
        table.port-table th.sticky-col, table.port-table td.sticky-col {
            position: sticky;
            left: 0;
            background: #fcfaf3;
            z-index: 2;
            border-right: 1px solid rgba(13, 24, 41, 0.10);
        }
        table.port-table th.sticky-col { background: #efe9d8; z-index: 3; }

        @media (max-width: 768px) {
            .gripen-joined { grid-template-columns: repeat(2, 1fr); }
            .gripen-jcell { border-bottom: 1px solid rgba(13, 24, 41, 0.09); }
        }
        </style>
        """
    )


def render_gripen_sidebar(current_page: str) -> None:
    """Render the deep-navy Gripen control panel sidebar across all pages."""
    with st.sidebar:
        st.html(
            """
            <div style="display:flex;align-items:center;gap:10px;padding:4px 2px 14px 2px;border-bottom:1px solid rgba(255,255,255,0.08);margin-bottom:10px;">
                <div style="width:28px;height:28px;border-radius:6px;background:rgba(214,168,78,0.16);border:1px solid rgba(214,168,78,0.45);color:#e6b85c;display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:800;">C</div>
                <div>
                    <div style="font-size:12px;font-weight:800;letter-spacing:0.12em;color:#f8fafc;">CARDS</div>
                    <div style="font-size:9px;letter-spacing:0.1em;color:#64748b;text-transform:uppercase;">REWARD PANEL</div>
                </div>
            </div>
            """
        )

        nav_items = [
            ("All Cards · Portfolio Matrix", "Overview (All Cards)"),
            ("HDFC Diners Club Black Metal", "HDFC DCBM · ••2360"),
            ("HSBC Live+ Credit Card", "HSBC Live+ · ••8690"),
            ("ICICI Sapphiro Dual (MC + Amex)", "ICICI Sapphiro · ••9009"),
        ]

        st.html('<div style="font-size:9.5px;font-weight:700;letter-spacing:0.1em;color:#64748b;text-transform:uppercase;padding:6px 4px 4px 4px;">CONTROL CENTER</div>')
        for idx, (target, label) in enumerate(nav_items):
            is_active = current_page == target
            if st.button(
                label,
                key=f"gripen_nav_{idx}_{current_page[:6]}",
                type="primary" if is_active else "secondary",
                use_container_width=True,
            ):
                if not is_active:
                    st.session_state["selected_card"] = target
                    st.rerun()

        st.html(
            """
            <div style="font-size:9.5px;font-weight:700;letter-spacing:0.1em;color:#64748b;text-transform:uppercase;padding:14px 4px 6px 4px;">INBOX TRACKED</div>
            <div style="font-size:11.5px;color:#94a3b8;padding:4px 8px;line-height:1.7;">
                • PhonePe SBI · ••3366<br/>
                • Airtel Axis · ••6969<br/>
                • Federal Scapia · ••6411<br/>
                • IDFC Millennia · ••4099
            </div>
            <div style="margin-top:22px;padding-top:12px;border-top:1px solid rgba(255,255,255,0.08);display:flex;align-items:center;gap:8px;">
                <div style="width:24px;height:24px;border-radius:5px;background:#d6a84e;color:#0d1829;font-weight:800;font-size:11px;display:flex;align-items:center;justify-content:center;">E</div>
                <span style="font-size:11.5px;color:#cbd5e1;font-weight:600;">ejaz.anwar</span>
            </div>
            """
        )
