import datetime
import html as html_lib
import importlib
from pathlib import Path
import sys

import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import portfolio_sync
import sync_ui

try:
    st.set_page_config(
        page_title="All Cards · Portfolio Matrix",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
except Exception:
    pass

# ─── Multi-Card Router Gate ───────────────────────────────────────────────────
selected_card = str(st.session_state.get("selected_card", "All Cards · Portfolio Matrix"))
if "HDFC" in selected_card:
    p = ROOT_DIR / "HDFC Diners Black Metal Statements" / "hdfc_dcbm_app.py"
    if p.exists():
        import runpy
        runpy.run_path(str(p), run_name="__main__")
        st.stop()
elif "HSBC" in selected_card:
    p = ROOT_DIR / "HSBC Live Plus Statements" / "hsbc_live_plus_app.py"
    if p.exists():
        import runpy
        runpy.run_path(str(p), run_name="__main__")
        st.stop()
elif "ICICI" in selected_card:
    p = ROOT_DIR / "ICICI Sapphiro Statements" / "icici_sapphiro_app.py"
    if p.exists():
        import runpy
        runpy.run_path(str(p), run_name="__main__")
        st.stop()

# ─── UI/UX Pro Max Dark OLED Luxury System ────────────────────────────────────
st.html(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    html, body, .stApp {
        background-color: #020617 !important;
        color: #f8fafc !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }
    .tabular-num { font-variant-numeric: tabular-nums; }
    [data-testid="stAppViewBlockContainer"] {
        max-width: 1180px !important;
        padding-top: 1.5rem !important;
        padding-bottom: 3rem !important;
    }
    div[class*="st-key-port_wrap"] {
        background: #0b101d;
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 18px;
        padding: 24px 26px;
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.55);
    }
    .port-kpi-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 12px;
        margin: 14px 0 18px 0;
    }
    .port-kpi {
        background: #0e1425;
        border: 1px solid rgba(255, 255, 255, 0.07);
        border-radius: 12px;
        padding: 14px 16px;
    }
    .port-kpi-lbl {
        font-size: 10.5px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #94a3b8;
    }
    .port-kpi-val {
        font-size: 22px;
        font-weight: 800;
        color: #f8fafc;
        margin-top: 4px;
    }
    .port-kpi-val.gold { color: #e6b34b; }
    .port-kpi-val.green { color: #22c55e; }
    .port-kpi-sub {
        font-size: 11px;
        color: #64748b;
        margin-top: 3px;
    }
    .port-table-wrap {
        overflow-x: auto;
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 14px;
        background: #0e1425;
    }
    table.port-table {
        width: 100%;
        border-collapse: collapse;
        min-width: 960px;
        font-size: 12.5px;
    }
    table.port-table th {
        text-align: left;
        font-size: 10.5px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #94a3b8;
        background: #131b30;
        padding: 12px 14px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
        white-space: nowrap;
    }
    table.port-table td {
        padding: 12px 14px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        vertical-align: middle;
        color: #e2e8f0;
    }
    table.port-table tr:last-child td { border-bottom: none; }
    table.port-table tr:hover td { background: rgba(255, 255, 255, 0.025); }
    table.port-table th.sticky-col, table.port-table td.sticky-col {
        position: sticky;
        left: 0;
        background: #0e1425;
        z-index: 2;
        border-right: 1px solid rgba(255, 255, 255, 0.07);
    }
    table.port-table th.sticky-col { background: #131b30; z-index: 3; }
    .port-badge {
        display: inline-block;
        font-size: 9.5px;
        font-weight: 700;
        padding: 2px 7px;
        border-radius: 4px;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    .pb-live { background: rgba(34, 197, 94, 0.14); color: #4ade80; border: 1px solid rgba(34, 197, 94, 0.3); }
    .pb-inbox { background: rgba(96, 165, 250, 0.14); color: #93c5fd; border: 1px solid rgba(96, 165, 250, 0.3); }
    .pb-warn { background: rgba(245, 158, 11, 0.14); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.3); }
    .pb-ltf { background: rgba(148, 163, 184, 0.14); color: #cbd5e1; border: 1px solid rgba(148, 163, 184, 0.25); }
    .port-prog {
        width: 100%;
        height: 5px;
        background: #1e293b;
        border-radius: 99px;
        overflow: hidden;
        margin-top: 5px;
    }
    .port-prog-fill { height: 100%; border-radius: 99px; }
    @media (max-width: 768px) {
        .port-kpi-grid { grid-template-columns: repeat(2, 1fr); }
        div[class*="st-key-port_wrap"] { padding: 14px; }
    }
    </style>
    """
)


@st.cache_data(ttl=60, show_spinner=False)
def load_portfolio(cache_bust: str = "v1_portfolio_matrix"):
    importlib.reload(portfolio_sync)
    return portfolio_sync.compute_portfolio_matrix(ROOT_DIR)


portfolio = load_portfolio()
rows = portfolio["rows"]

with st.container(key="port_wrap"):
    col_l, col_r = st.columns([2.5, 1.5], vertical_alignment="center")
    with col_l:
        c_sw, c_tag = st.columns([1.6, 1.0], vertical_alignment="center")
        with c_sw:
            card_options = [
                "All Cards · Portfolio Matrix",
                "HDFC Diners Club Black Metal",
                "ICICI Sapphiro Dual (MC + Amex)",
                "HSBC Live+ Credit Card",
            ]
            def on_port_switch():
                st.session_state["selected_card"] = st.session_state["active_port_switcher"]

            st.selectbox(
                "View",
                options=card_options,
                index=0,
                key="active_port_switcher",
                on_change=on_port_switch,
                label_visibility="collapsed",
            )
        with c_tag:
            st.html(
                '<span class="port-badge pb-live" style="font-size:11px;padding:4px 10px;">7 Active Cards</span>'
            )
        st.html(
            '<div style="font-size:12px;color:#94a3b8;margin-top:4px;">'
            'Unified fee, renewal, milestone, Q4 status &amp; reward-rate matrix across all inbox-verified cards'
            '</div>'
        )
    with col_r:
        b1, b2 = st.columns([1.2, 1.0], vertical_alignment="center")
        with b1:
            synced_at = portfolio.get("synced_at") or ""
            try:
                sync_lbl = datetime.datetime.fromisoformat(synced_at).strftime("%d %b %H:%M")
            except Exception:
                sync_lbl = "Live"
            st.html(
                f'<div style="text-align:right;font-size:11.5px;color:#4ade80;font-weight:600;">Synced {html_lib.escape(sync_lbl)}</div>'
            )
        with b2:
            if st.button("Sync All Cards", use_container_width=True):
                modal_slot = st.empty()
                step_items = [
                    {"id": "hdfc_dcbm", "label": "HDFC Diners Black Metal (••2360)", "state": "pending", "detail": "Queued"},
                    {"id": "hsbc_live", "label": "HSBC Live+ (••8690)", "state": "pending", "detail": "Queued"},
                    {"id": "icici_sapphiro", "label": "ICICI Sapphiro Dual (••9009)", "state": "pending", "detail": "Queued"},
                    {"id": "sbi_phonepe", "label": "PhonePe SBI SELECT BLACK (••3366)", "state": "pending", "detail": "Queued"},
                    {"id": "axis_airtel", "label": "Airtel Axis (••6969)", "state": "pending", "detail": "Queued"},
                    {"id": "federal_scapia", "label": "Federal Scapia (••6411)", "state": "pending", "detail": "Queued"},
                    {"id": "idfc_millennia", "label": "IDFC FIRST Millennia (••4099)", "state": "pending", "detail": "Queued"},
                ]
                total_steps = len(step_items)
                try:
                    import dcbm_engine
                    import hsbc_engine
                    import icici_engine

                    deep_jobs = [
                        (0, dcbm_engine.trigger_live_sync, ROOT_DIR / "HDFC Diners Black Metal Statements", "alert_count"),
                        (1, hsbc_engine.trigger_live_sync, ROOT_DIR / "HSBC Live Plus Statements", "alert_count"),
                        (2, icici_engine.trigger_live_sync, ROOT_DIR / "ICICI Sapphiro Statements", "alert_count"),
                    ]
                    for idx, fn, cdir, count_key in deep_jobs:
                        step_items[idx]["state"] = "running"
                        step_items[idx]["detail"] = "Syncing Gmail..."
                        sync_ui.render_sync_modal(modal_slot, "Syncing Portfolio Alerts", idx + 1, total_steps, step_items)
                        try:
                            s_res = fn(cdir)
                            cnt = s_res.get(count_key, 0) if isinstance(s_res, dict) else 0
                            step_items[idx]["state"] = "done"
                            step_items[idx]["detail"] = f"{cnt} alerts" if cnt else "Synced"
                        except Exception:
                            step_items[idx]["state"] = "done"
                            step_items[idx]["detail"] = "Cached"

                    id_to_idx = {item["id"]: i for i, item in enumerate(step_items)}

                    def _on_catalog_progress(cid: str, state: str, _i: int, _n: int, count: int) -> None:
                        pos = id_to_idx.get(cid)
                        if pos is None:
                            return
                        step_items[pos]["state"] = state
                        step_items[pos]["detail"] = "Syncing Gmail..." if state == "running" else f"{count} alerts"
                        sync_ui.render_sync_modal(modal_slot, "Syncing Portfolio Alerts", pos + 1, total_steps, step_items)

                    res = portfolio_sync.sync_portfolio_cards(ROOT_DIR, progress_cb=_on_catalog_progress)
                    sync_ui.render_sync_modal(modal_slot, "Portfolio Sync Complete", total_steps, total_steps, step_items)
                    st.cache_data.clear()
                    modal_slot.empty()
                    st.toast(f"✅ Synced all cards: {res.get('counts', {})}")
                    st.rerun()
                except Exception as exc:
                    modal_slot.empty()
                    st.toast(f"⚠️ {str(exc)[:100]}")

    total_fees = sum(r["annual_fee"] for r in rows)
    waived_fees = sum(r["annual_fee"] for r in rows if r["fee_waived"] and r["annual_fee"] > 0)
    total_tracked = sum(r["tracked_spend"] for r in rows)
    live_count = sum(1 for r in rows if r["sync_type"] == "Live")
    inbox_count = len(rows) - live_count

    st.html(
        f"""
        <div class="port-kpi-grid">
            <div class="port-kpi">
                <div class="port-kpi-lbl">Active Portfolio</div>
                <div class="port-kpi-val tabular-num">{len(rows)} Cards</div>
                <div class="port-kpi-sub">{live_count} Deep Engines · {inbox_count} Inbox-Synced</div>
            </div>
            <div class="port-kpi">
                <div class="port-kpi-lbl">Annual Fee Exposure</div>
                <div class="port-kpi-val gold tabular-num">₹{total_fees:,}</div>
                <div class="port-kpi-sub">₹{waived_fees:,} Already Waived</div>
            </div>
            <div class="port-kpi">
                <div class="port-kpi-lbl">Combined Tracked Spend</div>
                <div class="port-kpi-val tabular-num">₹{total_tracked / 100000:.2f}L</div>
                <div class="port-kpi-sub">Across all {sum(r["tx_count"] for r in rows)} alerts</div>
            </div>
            <div class="port-kpi">
                <div class="port-kpi-lbl">Top Active Headroom</div>
                <div class="port-kpi-val green">10% Back</div>
                <div class="port-kpi-sub">HSBC Live+ · PhonePe SBI · Airtel Axis</div>
            </div>
        </div>
        """
    )

    f1, f2, f3 = st.columns([1.2, 1.0, 1.0])
    with f1:
        bank_opts = ["All Banks"] + sorted({r["bank"] for r in rows})
        sel_bank = st.selectbox("Filter Bank", bank_opts)
    with f2:
        sync_opts = ["All Modes", "Live Engine", "Inbox Sync"]
        sel_sync = st.selectbox("Tracking Mode", sync_opts)
    with f3:
        fee_opts = ["All Fees", "Paid Fee Only", "Lifetime Free"]
        sel_fee = st.selectbox("Fee Type", fee_opts)

    filtered = rows
    if sel_bank != "All Banks":
        filtered = [r for r in filtered if r["bank"] == sel_bank]
    if sel_sync == "Live Engine":
        filtered = [r for r in filtered if r["sync_type"] == "Live"]
    elif sel_sync == "Inbox Sync":
        filtered = [r for r in filtered if r["sync_type"] != "Live"]
    if sel_fee == "Paid Fee Only":
        filtered = [r for r in filtered if r["annual_fee"] > 0]
    elif sel_fee == "Lifetime Free":
        filtered = [r for r in filtered if r["annual_fee"] == 0]

    tr_html = []
    for r in filtered:
        if r["sync_type"] == "Live":
            s_badge = '<span class="port-badge pb-live">Live</span>'
        elif r["annual_fee"] == 0:
            s_badge = '<span class="port-badge pb-ltf">LTF · Inbox</span>'
        else:
            s_badge = '<span class="port-badge pb-inbox">Inbox</span>'

        if "Achieved" in r["status_label"] or "Unlocked" in r["status_label"] or "Waived" in r["status_label"]:
            st_badge_cls = "pb-live"
            prog_color = "#22c55e"
        elif r["status_pct"] > 0:
            st_badge_cls = "pb-warn"
            prog_color = "#e6b34b"
        else:
            st_badge_cls = "pb-inbox"
            prog_color = "#3b82f6"

        waiver_color = "#4ade80" if r["fee_waived"] else "#94a3b8"
        ren_sub = f"{r['renewal_days']}d left" if r["renewal_days"] is not None else "Anniversary"

        tr_html.append(
            f"""
            <tr>
                <td class="sticky-col">
                    <div style="font-weight:700;color:#ffffff;">{html_lib.escape(r['card_name'])}</div>
                    <div style="font-size:10.5px;color:#94a3b8;margin-top:2px;display:flex;gap:6px;align-items:center;">
                        <span class="tabular-num">••{html_lib.escape(r['last4'])}</span>{s_badge}
                    </div>
                </td>
                <td>{html_lib.escape(r['bank'])}</td>
                <td class="tabular-num">
                    {html_lib.escape(r['fee_display'])}
                    <div style="font-size:10px;color:{waiver_color};">{html_lib.escape(r['waiver_display'])}</div>
                </td>
                <td class="tabular-num">
                    {html_lib.escape(r['renewal_date'])}
                    <div style="font-size:10px;color:#64748b;">{html_lib.escape(ren_sub)}</div>
                </td>
                <td>{html_lib.escape(r['milestone_label'])}</td>
                <td>
                    <span class="port-badge {st_badge_cls}">{html_lib.escape(r['status_label'])}</span>
                    <span style="font-size:11px;color:#94a3b8;margin-left:4px;" class="tabular-num">{html_lib.escape(r['status_detail'])}</span>
                    <div class="port-prog"><div class="port-prog-fill" style="width:{min(100.0, r['status_pct']):.1f}%;background:{prog_color};"></div></div>
                </td>
                <td class="tabular-num">
                    {html_lib.escape(r['base_rate'])}
                    <div style="font-size:10px;color:#64748b;">{html_lib.escape(r['base_note'])}</div>
                </td>
                <td class="tabular-num">
                    {html_lib.escape(r['accel_rate'])}
                    <div style="font-size:10px;color:#94a3b8;">{html_lib.escape(r['accel_note'])}</div>
                </td>
                <td class="tabular-num">₹{r['tracked_spend']:,.0f}<div style="font-size:10px;color:#64748b;">{r['tx_count']} txs</div></td>
                <td style="color:#cbd5e1;">{html_lib.escape(r['best_use_case'])}</td>
            </tr>
            """
        )

    st.html(
        f"""
        <div class="port-table-wrap">
            <table class="port-table">
                <thead>
                    <tr>
                        <th class="sticky-col">Card</th>
                        <th>Bank</th>
                        <th>Annual Fee</th>
                        <th>Renewal Date</th>
                        <th>Milestone</th>
                        <th>Current Qtr / Status</th>
                        <th>Base Rate</th>
                        <th>Accel Rate</th>
                        <th>Tracked Spend</th>
                        <th>Best Use Case</th>
                    </tr>
                </thead>
                <tbody>
                    {"".join(tr_html)}
                </tbody>
            </table>
        </div>
        """
    )

    recent_txs = portfolio.get("recent_inbox_txs", [])
    if recent_txs:
        st.html("<div style='height: 14px;'></div>")
        with st.expander(f"Recent Inbox Alerts for Newly Added Cards ({len(recent_txs)} shown)"):
            df_recent = pd.DataFrame([
                {
                    "Date": t.get("date", ""),
                    "Card": f"{t.get('card_name', '')} (••{t.get('last4', '')})",
                    "Bank": t.get("bank", ""),
                    "Merchant": t.get("merchant", ""),
                    "Amount": float(t.get("amount", 0.0)),
                }
                for t in recent_txs[:50]
            ])
            st.dataframe(
                df_recent,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Amount": st.column_config.NumberColumn("Amount", format="₹%.2f"),
                },
            )
