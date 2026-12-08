import datetime
import importlib
from pathlib import Path
import sys

import pandas as pd
import streamlit as st

CARD_DIR = Path(__file__).resolve().parent
ROOT_DIR = CARD_DIR.parent
if str(CARD_DIR) not in sys.path:
    sys.path.insert(0, str(CARD_DIR))
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import icici_engine
import sync_ui

# ─── Page Configuration ────────────────────────────────────────────────────────
try:
    st.set_page_config(
        page_title="ICICI Sapphiro Dual · Control Center",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
except Exception:
    pass

# ─── Multi-Card Router Gate ───────────────────────────────────────────────────
selected_card = str(st.session_state.get("selected_card", "ICICI Sapphiro Dual (MC + Amex)"))
if "HDFC" in selected_card:
    hdfc_app_path = ROOT_DIR / "HDFC Diners Black Metal Statements" / "hdfc_dcbm_app.py"
    if hdfc_app_path.exists():
        import runpy
        runpy.run_path(str(hdfc_app_path), run_name="__main__")
        st.stop()
elif "HSBC" in selected_card:
    hsbc_app_path = ROOT_DIR / "HSBC Live Plus Statements" / "hsbc_live_plus_app.py"
    if hsbc_app_path.exists():
        import runpy
        runpy.run_path(str(hsbc_app_path), run_name="__main__")
        st.stop()
elif "All Cards" in selected_card:
    port_app_path = ROOT_DIR / "portfolio_overview_app.py"
    if port_app_path.exists():
        import runpy
        runpy.run_path(str(port_app_path), run_name="__main__")
        st.stop()

# ─── Haute Metal Luxury Design System (Obsidian Executive) ────────────────────
st.html(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200');

    html, body, [class*="css"], .stMarkdown, p, div, label, span, h1, h2, h3, h4, h5, h6 {
        font-family: 'Outfit', -apple-system, BlinkMacSystemFont, sans-serif !important;
        color: #f8fafc;
    }
    .stApp {
        background-color: #090d16 !important;
        color: #f8fafc !important;
    }
    [data-testid="stToolbar"], #stDecoration { display: none !important; }
    header[data-testid="stHeader"] {
        height: 0 !important;
        min-height: 0 !important;
        padding: 0 !important;
        background-color: #090d16 !important;
    }
    .block-container, div[data-testid="stMainBlockContainer"], [data-testid="stAppViewBlockContainer"] {
        padding-top: 1.2rem !important;
        padding-bottom: 3rem !important;
        max-width: 1260px !important;
        margin-left: auto !important;
        margin-right: auto !important;
        background-color: #090d16 !important;
    }
    .tabular-num, [data-testid="stDataFrame"], table {
        font-variant-numeric: tabular-nums lining-nums;
    }
    [data-testid="stIconMaterial"], .material-symbols-rounded, span[data-testid="stIconMaterial"] {
        font-family: 'Material Symbols Rounded' !important;
        font-weight: normal !important;
        font-style: normal !important;
        font-size: 20px !important;
        line-height: 1 !important;
        display: inline-block !important;
        white-space: nowrap !important;
    }
    div[class*="st-key-metal_wrap"] {
        background: #090d16 !important;
        border: 1px solid rgba(96, 165, 250, 0.25) !important;
        border-radius: 18px !important;
        padding: 24px !important;
        box-shadow: 0 12px 36px rgba(0, 0, 0, 0.35) !important;
        margin-bottom: 24px !important;
    }
    div[class*="st-key-metal_wrap"] > div[data-testid="stVerticalBlock"] {
        gap: 16px !important;
    }
    .metal-divider-line {
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
        margin: 8px 0 18px 0;
    }
    .metal-pill-status {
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
    }
    .status-dot-green {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: #10b981;
        box-shadow: 0 0 8px #10b981;
    }
    .metal-pill-sapphire {
        background: rgba(96, 165, 250, 0.14);
        color: #93c5fd;
        border: 1px solid rgba(96, 165, 250, 0.35);
        border-radius: 6px;
    }
    .metal-bento {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 16px;
        margin-bottom: 16px;
    }
    .metal-box {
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
    }
    .metal-box::before {
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0; height: 1px;
        background: linear-gradient(90deg, transparent, rgba(96, 165, 250, 0.55), rgba(212, 175, 55, 0.45), transparent);
    }
    .metal-label-sm {
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #94a3b8;
        margin-bottom: 4px;
    }
    .metal-hero-num {
        font-size: 36px;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #ffffff;
        line-height: 1.1;
    }
    .metal-hero-num.sapphire {
        background: linear-gradient(135deg, #ffffff 35%, #60a5fa 100%) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
    }
    .metal-hero-num.emerald {
        color: #34d399 !important;
    }
    .metal-track {
        background: rgba(255, 255, 255, 0.08);
        height: 6px;
        border-radius: 999px;
        overflow: hidden;
        margin: 12px 0 8px 0;
    }
    .metal-fill-sapphire {
        background: linear-gradient(90deg, #3b82f6 0%, #93c5fd 100%);
        height: 100%;
        border-radius: 999px;
    }
    .metal-subgrid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 8px;
        margin-top: 14px;
    }
    .metal-subchip {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 10px;
        padding: 10px 12px;
    }
    .metal-subchip-title {
        font-size: 10.5px;
        color: #94a3b8;
        display: flex;
        justify-content: space-between;
        margin-bottom: 2px;
    }
    .metal-subchip-val {
        font-size: 15px;
        font-weight: 700;
        color: #f1f5f9;
    }
    .metal-balance-strip {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 10px;
        padding: 10px 14px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-top: 12px;
    }
    .metal-stat-item { display: flex; flex-direction: column; }
    .metal-stat-label {
        font-size: 10px;
        color: #64748b;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    .metal-stat-val {
        font-size: 13.5px;
        font-weight: 700;
        color: #e2e8f0;
        margin-top: 2px;
    }
    .metal-milestones {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 12px;
    }
    .metal-ms-card {
        background: #0f1523;
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 12px;
        padding: 16px 18px;
        position: relative;
        box-sizing: border-box;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
    }
    .metal-ms-badge {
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
    }
    .metal-ms-badge.amber {
        background: rgba(245, 158, 11, 0.15);
        color: #fbbf24;
        border-color: rgba(245, 158, 11, 0.3);
    }
    .metal-ms-name {
        font-size: 11.5px;
        font-weight: 600;
        color: #94a3b8;
        margin-bottom: 4px;
    }
    .metal-ms-benefit {
        font-size: 16px;
        font-weight: 800;
        color: #ffffff;
        margin-bottom: 6px;
    }
    .metal-ms-sub {
        font-size: 11.5px;
        color: #64748b;
    }
    @media (max-width: 768px) {
        .metal-bento, .metal-milestones { grid-template-columns: 1fr; }
    }
    </style>
    """
)


@st.cache_data(ttl=120, show_spinner=False)
def load_icici_data(cache_bust_key: str = "v2_anniversary_milestones"):
    importlib.reload(icici_engine)
    return icici_engine.compute_all_dashboard_data(CARD_DIR)


data = load_icici_data()
port = data["portfolio"]
gates = data["gates"]
ms = gates["milestone"]

# ─── Top Header Bar & Hero Frame (Obsidian Executive) ──────────────────────────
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
            current_card = st.session_state.get("selected_card", "ICICI Sapphiro Dual (MC + Amex)")
            if current_card not in card_options:
                current_card = "ICICI Sapphiro Dual (MC + Amex)"

            def on_icici_card_change():
                st.session_state["selected_card"] = st.session_state["active_icici_card_switcher"]

            st.selectbox(
                "Credit Card",
                options=card_options,
                index=card_options.index(current_card),
                key="active_icici_card_switcher",
                on_change=on_icici_card_change,
                label_visibility="collapsed",
            )
        with badge_col:
            st.html(
                """
                <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
                    <div style="width: 44px; height: 24px; background: linear-gradient(135deg, #1e3a8a 0%, #0f172a 100%); border: 1px solid rgba(96, 165, 250, 0.45); border-radius: 4px; display: flex; align-items: center; justify-content: center; font-size: 8.5px; font-weight: 800; color: #93c5fd; letter-spacing: 0.05em;">ICICI</div>
                    <span style="font-size: 12px; font-weight: 700; color: #cbd5e1; background: rgba(255,255,255,0.06); padding: 3px 8px; border-radius: 6px; border: 1px solid rgba(255,255,255,0.1);" class="tabular-num">
                        ••9009 & ••9006
                    </span>
                    <span class="metal-pill-sapphire" style="font-size: 11px; font-weight: 700; padding: 2px 7px;">
                        Sapphiro Dual
                    </span>
                </div>
                """
            )
        st.html(
            f"""
            <div style="font-size: 12px; color: #64748b; font-weight: 500; margin-top: 3px;">
                Shared Limit <span class="tabular-num" style="color: #94a3b8; font-weight: 600;">₹{port['credit_limit']:,.0f}</span> • Anniversary Year: <span style="color: #94a3b8; font-weight: 600;">{data['anniversary_label']}</span>
            </div>
            """
        )

    with col_head_right:
        sync_time_str = data["sync_metadata"].get("last_synced", "")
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
            if st.button("Sync Alerts", use_container_width=True):
                modal_slot = st.empty()
                sync_items = [
                    {"label": "ICICI Alerts & Statements (••9009 / ••9006)", "state": "running", "detail": "Syncing..."},
                    {"label": "EMI Signals & Milestone Gates", "state": "pending", "detail": "Queued"},
                ]
                sync_ui.render_sync_modal(modal_slot, "Syncing ICICI Sapphiro Dual", 1, 2, sync_items)
                try:
                    sync_res = icici_engine.trigger_live_sync(CARD_DIR)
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
                    st.toast(f"ℹ️ Using cached ledger ({friendly_time}) • {str(exc)[:80]}")

    st.html("<div class='metal-divider-line'></div>")

    # ─── SECTION 1: HERO BENTO (OBSIDIAN EXECUTIVE DUAL-CARD & MILESTONE ELIGIBILITY) ──
    st.html(
        f"""
        <div class="metal-bento">
            <!-- Left Bento: Dual-Card Portfolio & Shared Credit -->
            <div class="metal-box">
                <div>
                    <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                        <div>
                            <div class="metal-label-sm">Sapphiro Dual Portfolio · {data['fy_label']}</div>
                            <div style="font-size: 16px; font-weight: 700; color: #ffffff;">Net Out-of-Pocket Spend</div>
                        </div>
                        <span class="metal-pill-sapphire" style="font-size: 11px; font-weight: 700; padding: 3px 8px;">
                            AMEX + MC
                        </span>
                    </div>

                    <div style="margin-top: 14px; display: flex; align-items: baseline; gap: 8px; flex-wrap: wrap;">
                        <span class="metal-hero-num tabular-num sapphire">₹{port['net_fy']:,.2f}</span>
                        <span style="font-size: 13px; color: #94a3b8; font-weight: 600;">across both networks</span>
                    </div>

                    <div class="metal-track">
                        <div class="metal-fill-sapphire" style="width: {min(100.0, port['amex_pct'])}%;"></div>
                    </div>

                    <div style="display: flex; justify-content: space-between; font-size: 11.5px; color: #64748b;">
                        <span>Available Limit: <b class="tabular-num" style="color: #cbd5e1;">₹{port['available_credit']:,.0f} / ₹{port['credit_limit']:,.0f}</b></span>
                        <span>Utilization: <b class="tabular-num" style="color: #cbd5e1;">{port['utilization_pct']:.1f}%</b></span>
                    </div>
                </div>

                <div class="metal-subgrid">
                    <div class="metal-subchip">
                        <div class="metal-subchip-title">
                            <span>Amex ••9006</span>
                            <span style="color: #93c5fd; font-weight: 700;">{port['amex_pct']:.1f}%</span>
                        </div>
                        <div class="metal-subchip-val tabular-num">₹{port['amex_net']:,.2f}</div>
                        <div style="font-size: 10px; color: #64748b; margin-top: 1px;">Net FY spend</div>
                    </div>
                    <div class="metal-subchip">
                        <div class="metal-subchip-title">
                            <span>Mastercard ••9009</span>
                            <span style="color: #e5c76b; font-weight: 700;">{port['mc_pct']:.1f}%</span>
                        </div>
                        <div class="metal-subchip-val tabular-num">₹{port['mc_net']:,.2f}</div>
                        <div style="font-size: 10px; color: #64748b; margin-top: 1px;">Net FY spend</div>
                    </div>
                </div>
            </div>

            <!-- Right Bento: Milestone Eligibility & EMI Exclusion Funnel -->
            <div class="metal-box">
                <div>
                    <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                        <div>
                            <div class="metal-label-sm">Milestone & Gate Eligible · {data['anniversary_label']}</div>
                            <div style="font-size: 12px; color: #64748b;">Excludes EMI, Fuel, Rent, Wallet & Govt Spends</div>
                        </div>
                        <span style="background: rgba(16, 185, 129, 0.15); color: #34d399; font-size: 11px; font-weight: 700; padding: 3px 8px; border-radius: 6px; border: 1px solid rgba(16,185,129,0.3);">
                            {ms['unlocked_rp']:,} Bonus RP Unlocked
                        </span>
                    </div>

                    <div style="margin-top: 14px; display: flex; align-items: baseline; justify-content: space-between; flex-wrap: wrap; gap: 8px;">
                        <div>
                            <div class="metal-hero-num tabular-num emerald">₹{ms['eligible_spend']:,.2f}</div>
                            <div style="font-size: 12px; color: #94a3b8; font-weight: 600; margin-top: 2px;">
                                Eligible Anniversary Spend
                            </div>
                        </div>
                        <div style="text-align: right;">
                            <div style="font-size: 18px; font-weight: 800; color: #fbbf24;" class="tabular-num">₹{port['emi_fy']:,.2f}</div>
                            <div style="font-size: 10.5px; color: #64748b;">EMI Excluded (No-Cost / SmartEMI)</div>
                        </div>
                    </div>
                </div>

                <div>
                    <div class="metal-balance-strip">
                        <div class="metal-stat-item">
                            <span class="metal-stat-label">FY Gross</span>
                            <span class="metal-stat-val tabular-num" style="color: #f1f5f9;">₹{port['gross_fy']:,.0f}</span>
                        </div>
                        <div style="width: 1px; min-width: 1px; height: 26px; background: rgba(255,255,255,0.12); margin: 0 4px;"></div>
                        <div class="metal-stat-item">
                            <span class="metal-stat-label">Refunds</span>
                            <span class="metal-stat-val tabular-num" style="color: #f87171;">-₹{port['refunds_fy']:,.0f}</span>
                        </div>
                        <div style="width: 1px; min-width: 1px; height: 26px; background: rgba(255,255,255,0.12); margin: 0 4px;"></div>
                        <div class="metal-stat-item">
                            <span class="metal-stat-label">EMI Excl.</span>
                            <span class="metal-stat-val tabular-num" style="color: #fbbf24;">-₹{port['emi_fy']:,.0f}</span>
                        </div>
                        <div style="width: 1px; min-width: 1px; height: 26px; background: rgba(255,255,255,0.12); margin: 0 4px;"></div>
                        <div class="metal-stat-item">
                            <span class="metal-stat-label">Unbilled</span>
                            <span class="metal-stat-val tabular-num" style="color: #93c5fd;">₹{port['unbilled_total']:,.0f}</span>
                        </div>
                    </div>
                    <div style="font-size: 10.5px; color: #64748b; text-align: center; margin-top: 8px;">
                        Next Milestone Tier: <b class="tabular-num" style="color: #cbd5e1;">₹{ms['next_target']:,}</b> ({ms['next_tier_rp']:,} RP) • <b class="tabular-num" style="color: #34d399;">₹{ms['remaining_to_next']:,.0f}</b> to go
                    </div>
                </div>
            </div>
        </div>
        """
    )

    # ─── SECTION 2: SPEND GATES & MILESTONES ROW ───────────────────────────────
    bms = gates["bms"]
    lounge = gates["lounge"]
    waiver = gates["waiver"]

    bms_badge_cls = "metal-ms-badge" if bms["met"] else "metal-ms-badge amber"
    bms_badge_txt = "Unlocked ✓" if bms["met"] else f"{bms['pct']}%"

    lounge_badge_cls = "metal-ms-badge" if lounge["met"] else "metal-ms-badge amber"
    lounge_badge_txt = "Unlocked ✓" if lounge["met"] else f"{lounge['pct']}%"

    ms_badge_cls = "metal-ms-badge" if ms["unlocked_rp"] > 0 else "metal-ms-badge amber"
    ms_badge_txt = f"{ms['unlocked_rp']:,} RP ✓" if ms["unlocked_rp"] > 0 else f"{ms['pct_to_first']}%"

    st.html(
        f"""
        <div class="metal-milestones">
            <div class="metal-ms-card">
                <span class="{bms_badge_cls}">{bms_badge_txt}</span>
                <div class="metal-ms-name">{data['q_label']} · BookMyShow BOGO</div>
                <div class="metal-ms-benefit">2× ₹500 Off / Month</div>
                <div class="metal-ms-sub tabular-num">₹{bms['spend']:,.0f} / ₹{bms['target']:,.0f} eligible ({data['q_days_left']}d left)</div>
            </div>
            <div class="metal-ms-card">
                <span class="{lounge_badge_cls}">{lounge_badge_txt}</span>
                <div class="metal-ms-name">{data['q_label']} · Domestic Lounge Gate</div>
                <div class="metal-ms-benefit">4 Visits Next Quarter</div>
                <div class="metal-ms-sub tabular-num">₹{lounge['spend']:,.0f} / ₹{lounge['target']:,.0f} • ₹{lounge['remaining']:,.0f} left</div>
            </div>
            <div class="metal-ms-card">
                <span class="{ms_badge_cls}">{ms_badge_txt}</span>
                <div class="metal-ms-name">Anniversary Milestone Ladder</div>
                <div class="metal-ms-benefit">4,000 → 20,000 Bonus RP</div>
                <div class="metal-ms-sub tabular-num">₹{ms['eligible_spend']:,.0f} / ₹{ms['next_target']:,} • ₹{waiver['spend']:,.0f} / ₹6L waiver</div>
            </div>
        </div>
        """
    )

# ─── SECTION 3: INTERACTIVE TABS ──────────────────────────────────────────────
tab_ledger, tab_history, tab_perks = st.tabs([
    "Live reconciled ledger",
    "Monthly & dual-card history",
    "Milestones & perks tracker",
])

with tab_ledger:
    c1, c2, c3, c4 = st.columns([1.0, 1.1, 1.3, 0.7], vertical_alignment="bottom")
    with c1:
        card_filter = st.selectbox("Network", ["All Cards", "AMEX ••9006", "MC ••9009"])
    with c2:
        status_filter = st.selectbox("Status", ["All", "UNBILLED", "EMI (EXCLUDED)", "SETTLED", "REFUNDED", "DISCOUNTED"])
    with c3:
        search_q = st.text_input("Search merchant...", placeholder="e.g. Reliance, Amazon, Flipkart, Goibibo")

    txs = data["transactions"]
    if card_filter != "All Cards":
        txs = [t for t in txs if t["card_label"] == card_filter]
    if status_filter != "All":
        txs = [t for t in txs if t["status"] == status_filter]
    if search_q:
        txs = [t for t in txs if search_q.lower() in t["merchant"].lower()]

    if txs:
        f_gross = sum(t["gross_amount"] for t in txs)
        f_elig = sum(t["net_amount"] for t in txs if t["eligible"])
        f_emi = sum(t["net_amount"] for t in txs if t["is_emi"])
        f_net = sum(t["net_amount"] for t in txs)

        st.html(
            f"""
            <div style="display: flex; gap: 12px; flex-wrap: wrap; margin: 12px 0 16px 0;">
                <div style="background: #0f1523; border: 1px solid rgba(255,255,255,0.08); padding: 8px 14px; border-radius: 10px;">
                    <span style="font-size: 11px; color: #94a3b8; font-weight: 600;">Transactions:</span>
                    <span style="font-size: 14px; font-weight: 700; color: #f8fafc; margin-left: 6px;" class="tabular-num">{len(txs)}</span>
                </div>
                <div style="background: #0f1523; border: 1px solid rgba(255,255,255,0.08); padding: 8px 14px; border-radius: 10px;">
                    <span style="font-size: 11px; color: #94a3b8; font-weight: 600;">Milestone Eligible:</span>
                    <span style="font-size: 14px; font-weight: 700; color: #34d399; margin-left: 6px;" class="tabular-num">₹{f_elig:,.2f}</span>
                </div>
                <div style="background: #0f1523; border: 1px solid rgba(255,255,255,0.08); padding: 8px 14px; border-radius: 10px;">
                    <span style="font-size: 11px; color: #94a3b8; font-weight: 600;">EMI Excluded:</span>
                    <span style="font-size: 14px; font-weight: 700; color: #fbbf24; margin-left: 6px;" class="tabular-num">₹{f_emi:,.2f}</span>
                </div>
                <div style="background: #0f1523; border: 1px solid rgba(255,255,255,0.08); padding: 8px 14px; border-radius: 10px;">
                    <span style="font-size: 11px; color: #94a3b8; font-weight: 600;">Net Total:</span>
                    <span style="font-size: 14px; font-weight: 700; color: #93c5fd; margin-left: 6px;" class="tabular-num">₹{f_net:,.2f}</span>
                </div>
            </div>
            """
        )

        df_tx = pd.DataFrame(
            [
                {
                    "Date": t["date"],
                    "Card": t["card_label"],
                    "Merchant": t["merchant"],
                    "Gross Alert": t["gross_amount"],
                    "Refund": t["refund_amount"],
                    "Net Amount": t["net_amount"],
                    "Eligible": t["eligible"],
                    "Status": t["status"],
                }
                for t in txs
            ]
        )
        with c4:
            st.download_button(
                label="Export CSV",
                data=df_tx.to_csv(index=False).encode("utf-8"),
                file_name=f"icici_sapphiro_{datetime.date.today().isoformat()}.csv",
                mime="text/csv",
                use_container_width=True,
            )

        st.dataframe(
            df_tx,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Gross Alert": st.column_config.NumberColumn("Gross Alert", format="₹%.2f"),
                "Refund": st.column_config.NumberColumn("Refund", format="₹%.2f"),
                "Net Amount": st.column_config.NumberColumn("Net Amount", format="₹%.2f"),
                "Eligible": st.column_config.CheckboxColumn("Milestone Eligible"),
            },
        )
    else:
        st.info("No transactions match the selected filters.")

with tab_history:
    st.markdown(f"##### Monthly Dual-Card Spend Breakdown ({data['fy_label']})")
    history = data.get("monthly_history", [])
    if history:
        df_hist = pd.DataFrame(
            [
                {
                    "Month": h["label"],
                    "Eligible Spend": h["eligible_spend"],
                    "EMI Excluded": h["emi_excluded"],
                    "Refunds": h["refunds"],
                    "Net Spend": h["net_spend"],
                    "Amex ••9006": h["amex_spend"],
                    "MC ••9009": h["mc_spend"],
                    "Txns": h["tx_count"],
                }
                for h in history
            ]
        )
        st.dataframe(
            df_hist,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Eligible Spend": st.column_config.NumberColumn("Eligible Spend", format="₹%.2f"),
                "EMI Excluded": st.column_config.NumberColumn("EMI Excluded", format="₹%.2f"),
                "Refunds": st.column_config.NumberColumn("Refunds", format="₹%.2f"),
                "Net Spend": st.column_config.NumberColumn("Net Spend", format="₹%.2f"),
                "Amex ••9006": st.column_config.NumberColumn("Amex ••9006", format="₹%.2f"),
                "MC ••9009": st.column_config.NumberColumn("MC ••9009", format="₹%.2f"),
            },
        )

with tab_perks:
    golf = gates["golf"]
    st.markdown(f"##### Anniversary Milestone Ladder ({data['anniversary_label']} · ₹0.25 / RP)")
    ladder_rows = [
        {
            "Milestone Tier": t["label"],
            "Spend Threshold": t["threshold"],
            "Tier Bonus": f"+{t['tier_rp']:,} RP",
            "Cumulative RP": f"{t['cumulative_rp']:,} RP",
            "Reward Value": t["value_inr"],
            "Status": "Achieved ✓" if t["achieved"] else f"Need ₹{max(0.0, t['threshold'] - ms['eligible_spend']):,.0f}",
        }
        for t in ms["tiers"]
    ]
    st.dataframe(
        pd.DataFrame(ladder_rows),
        use_container_width=True,
        hide_index=True,
        column_config={
            "Spend Threshold": st.column_config.NumberColumn("Spend Threshold", format="₹%d"),
            "Reward Value": st.column_config.NumberColumn("Cash/Voucher Value", format="₹%.0f"),
        },
    )

    st.markdown("##### Lifestyle & Travel Perks Tracker")
    perks_rows = [
        {
            "Benefit": "BookMyShow BOGO (Movies & Events)",
            "Entitlement": "Buy 1 Get 1 up to ₹500 off, 2× per month",
            "Spend Requirement": "₹25,000 eligible in preceding quarter",
            "Progress": f"₹{bms['spend']:,.0f} / ₹25,000 ({bms['pct']}%)",
            "Status": "Unlocked ✓" if bms["met"] else f"Need ₹{bms['remaining']:,.0f}",
        },
        {
            "Benefit": "Domestic Airport Lounge Access",
            "Entitlement": "4 complimentary visits per quarter",
            "Spend Requirement": "₹75,000 eligible in preceding quarter",
            "Progress": f"₹{lounge['spend']:,.0f} / ₹75,000 ({lounge['pct']}%)",
            "Status": "Unlocked ✓" if lounge["met"] else f"Need ₹{lounge['remaining']:,.0f}",
        },
        {
            "Benefit": "Golf Privileges",
            "Entitlement": "1 round/lesson per ₹50k spent (max 4/mo)",
            "Spend Requirement": f"₹50,000+ in {golf['prev_month']}",
            "Progress": f"₹{golf['prev_month_spend']:,.0f} ({golf['rounds_unlocked']}/{golf['max_rounds']} rounds)",
            "Status": f"{golf['rounds_unlocked']} Unlocked ✓" if golf["rounds_unlocked"] > 0 else "0 Rounds",
        },
        {
            "Benefit": "International Lounge (Priority Pass)",
            "Entitlement": "2 complimentary visits per calendar year",
            "Spend Requirement": "No quarterly spend threshold",
            "Progress": "Active",
            "Status": "Active ✓",
        },
        {
            "Benefit": "Annual Fee Waiver (₹3,500 + GST)",
            "Entitlement": "100% renewal fee waiver (if paid card)",
            "Spend Requirement": "₹6,00,000 eligible in anniversary year",
            "Progress": f"₹{waiver['spend']:,.0f} / ₹6,00,000 ({waiver['pct']}%)",
            "Status": "Waived ✓" if waiver["met"] else f"Need ₹{waiver['remaining']:,.0f}",
        },
    ]
    st.dataframe(pd.DataFrame(perks_rows), use_container_width=True, hide_index=True)

st.html(
    """
    <div style="text-align: center; font-size: 12px; color: #64748b; margin-top: 30px; border-top: 1px solid rgba(255, 255, 255, 0.08); padding-top: 15px;">
        ICICI Sapphiro Dual Dashboard (MC ••9009 & Amex ••9006) • Obsidian Executive • Built for Ejaz Anwar
    </div>
    """
)
