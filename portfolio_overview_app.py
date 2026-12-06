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

import gripen_theme
import portfolio_sync

try:
    st.set_page_config(
        page_title="cards.ejaz.portfolio · Control Panel",
        layout="wide",
        initial_sidebar_state="expanded",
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

gripen_theme.inject_gripen_theme()
gripen_theme.render_gripen_sidebar("All Cards · Portfolio Matrix")


@st.cache_data(ttl=60, show_spinner=False)
def load_portfolio(cache_bust: str = "v2_gripen_panel"):
    importlib.reload(portfolio_sync)
    return portfolio_sync.compute_portfolio_matrix(ROOT_DIR)


portfolio = load_portfolio()
rows = portfolio["rows"]

with st.container(key="port_wrap"):
    col_l, col_r = st.columns([2.6, 1.4], vertical_alignment="center")
    with col_l:
        synced_at = portfolio.get("synced_at") or ""
        try:
            sync_lbl = datetime.datetime.fromisoformat(synced_at).strftime("%d %b %H:%M")
        except Exception:
            sync_lbl = "Live"
        total_txs = sum(r["tx_count"] for r in rows)
        st.html(
            f"""
            <div>
                <div style="font-size:10px;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;color:#a87c2d;">— OVERVIEW</div>
                <div style="font-size:24px;font-weight:800;letter-spacing:-0.02em;color:#0d1829;margin-top:2px;">cards.ejaz.portfolio</div>
                <div style="font-size:11.5px;color:#64748b;margin-top:2px;" class="tabular-num">
                    {len(rows)} Active Cards · {total_txs} Synced Alerts · Last Sync {html_lib.escape(sync_lbl)}
                </div>
            </div>
            """
        )
    with col_r:
        c_sw, c_btn = st.columns([1.4, 1.0], vertical_alignment="center")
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
        with c_btn:
            if st.button("+ Sync All", use_container_width=True):
                with st.spinner("Syncing Gmail alerts across portfolio..."):
                    try:
                        res = portfolio_sync.sync_portfolio_cards(ROOT_DIR)
                        st.cache_data.clear()
                        st.toast(f"✅ Synced inbox cards: {res.get('counts', {})}")
                        st.rerun()
                    except Exception as exc:
                        st.toast(f"⚠️ {str(exc)[:100]}")

    total_fees = sum(r["annual_fee"] for r in rows)
    waived_fees = sum(r["annual_fee"] for r in rows if r["fee_waived"] and r["annual_fee"] > 0)
    waived_pct = int(round((waived_fees / total_fees) * 100)) if total_fees > 0 else 100
    total_tracked = sum(r["tracked_spend"] for r in rows)
    live_count = sum(1 for r in rows if r["sync_type"] == "Live")
    inbox_count = len(rows) - live_count

    st.html(
        f"""
        <div class="gripen-joined">
            <div class="gripen-jcell">
                <div class="gripen-jtop"><span class="gripen-jlbl">TRACKED SPEND</span><span class="gripen-jval">₹{total_tracked / 100000:.2f}L</span></div>
                <svg height="18" width="100%" viewBox="0 0 100 18" preserveAspectRatio="none"><polyline fill="none" stroke="#b8893a" stroke-width="1.6" points="0,14 18,12 36,9 54,11 72,5 90,7 100,4"/></svg>
                <div class="gripen-jsub">{live_count} deep engines · {inbox_count} inbox</div>
            </div>
            <div class="gripen-jcell">
                <div class="gripen-jtop"><span class="gripen-jlbl">FEES WAIVED</span><span class="gripen-jval">{waived_pct}%</span></div>
                <svg height="18" width="100%" viewBox="0 0 100 18" preserveAspectRatio="none"><polyline fill="none" stroke="#b8893a" stroke-width="1.6" points="0,12 25,12 50,8 75,8 100,5"/></svg>
                <div class="gripen-jsub">₹{waived_fees:,} of ₹{total_fees:,}</div>
            </div>
            <div class="gripen-jcell">
                <div class="gripen-jtop"><span class="gripen-jlbl">TOP RATE</span><span class="gripen-jval">10.0%</span></div>
                <svg height="18" width="100%" viewBox="0 0 100 18" preserveAspectRatio="none"><polyline fill="none" stroke="#b8893a" stroke-width="1.6" points="0,15 20,10 40,14 60,4 80,12 100,6"/></svg>
                <div class="gripen-jsub">HSBC · PhonePe SBI · Axis</div>
            </div>
            <div class="gripen-jcell">
                <div class="gripen-jtop"><span class="gripen-jlbl">NEXT GAP</span><span class="gripen-jval">₹28.8k</span></div>
                <div style="font-family:'JetBrains Mono',monospace;font-size:10px;color:#b8893a;letter-spacing:1px;">||||||||||||<span style="opacity:.25">||||||||</span></div>
                <div class="gripen-jsub">Sapphiro Q3 Lounge (31 Dec)</div>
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
            s_badge = '<span class="port-badge pb-ltf">LTF</span>'
        else:
            s_badge = '<span class="port-badge pb-inbox">Inbox</span>'

        if "Achieved" in r["status_label"] or "Unlocked" in r["status_label"] or "Waived" in r["status_label"]:
            st_badge_cls = "pb-live"
            prog_color = "#16805a"
            accent_color = "#16805a"
        elif r["status_pct"] > 0:
            st_badge_cls = "pb-warn"
            prog_color = "#c98a2c"
            accent_color = "#c98a2c"
        else:
            st_badge_cls = "pb-ltf"
            prog_color = "#64748b"
            accent_color = "#94a3b8"

        waiver_color = "#126b4b" if r["fee_waived"] else "#64748b"
        ren_sub = f"{r['renewal_days']}d left" if r["renewal_days"] is not None else "Anniversary"

        tr_html.append(
            f"""
            <tr>
                <td class="sticky-col" style="border-left: 3.5px solid {accent_color};">
                    <div style="font-weight:700;color:#0d1829;">{html_lib.escape(r['card_name'])}</div>
                    <div style="font-size:10.5px;color:#64748b;margin-top:2px;display:flex;gap:6px;align-items:center;">
                        <span class="tabular-num">••{html_lib.escape(r['last4'])}</span>{s_badge}
                    </div>
                </td>
                <td style="font-weight:600;">{html_lib.escape(r['bank'])}</td>
                <td class="tabular-num">
                    {html_lib.escape(r['fee_display'])}
                    <div style="font-size:10px;color:{waiver_color};font-weight:600;">{html_lib.escape(r['waiver_display'])}</div>
                </td>
                <td class="tabular-num">
                    {html_lib.escape(r['renewal_date'])}
                    <div style="font-size:10px;color:#64748b;">{html_lib.escape(ren_sub)}</div>
                </td>
                <td>{html_lib.escape(r['milestone_label'])}</td>
                <td>
                    <span class="port-badge {st_badge_cls}">{html_lib.escape(r['status_label'])}</span>
                    <span style="font-size:11px;color:#475569;margin-left:4px;" class="tabular-num">{html_lib.escape(r['status_detail'])}</span>
                    <div class="port-prog"><div class="port-prog-fill" style="width:{min(100.0, r['status_pct']):.1f}%;background:{prog_color};"></div></div>
                </td>
                <td class="tabular-num">
                    <span style="font-weight:700;">{html_lib.escape(r['base_rate'])}</span>
                    <div style="font-size:10px;color:#64748b;">{html_lib.escape(r['base_note'])}</div>
                </td>
                <td class="tabular-num">
                    <span style="font-weight:700;">{html_lib.escape(r['accel_rate'])}</span>
                    <div style="font-size:10px;color:#475569;">{html_lib.escape(r['accel_note'])}</div>
                </td>
                <td class="tabular-num">
                    <span style="font-weight:700;">₹{r['tracked_spend']:,.0f}</span>
                    <div style="font-size:10px;color:#64748b;">{r['tx_count']} txs</div>
                </td>
                <td style="color:#334155;font-weight:500;">{html_lib.escape(r['best_use_case'])}</td>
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
