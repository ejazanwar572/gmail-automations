#!/usr/bin/env python3
"""
Portfolio-wide Card Sync & Matrix Aggregator.
Syncs Gmail alerts for non-standalone cards (PhonePe SBI SELECT BLACK, Airtel Axis,
Federal Scapia, IDFC FIRST Millennia) and aggregates live data from DCBM, HSBC Live+,
and ICICI Sapphiro Dual into a unified portfolio matrix.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import importlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from typing import Any, Dict, List, Optional

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import alert_ingestion

IST = timezone(timedelta(hours=5, minutes=30))
CATALOG_FILE = ROOT_DIR / "portfolio_catalog.json"
CACHE_FILE = ROOT_DIR / "portfolio_alerts_cache.json"


def _strip_html(raw: str) -> str:
    no_style = re.sub(r"<style[^>]*>.*?</style>", " ", raw or "", flags=re.S | re.I)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", no_style)).strip()


def _parse_money(val: str) -> float:
    return float(val.replace(",", "").strip())


def _parse_email_date(raw_dt: str) -> str:
    if not raw_dt:
        return ""
    try:
        return parsedate_to_datetime(raw_dt).astimezone(IST).strftime("%Y-%m-%d")
    except Exception:
        return ""


def parse_card_alert(card_id: str, subject: str, body: str, snippet: str, raw_dt: str) -> Optional[Dict[str, Any]]:
    """Parse amount, merchant, and date from bank-specific Gmail transaction alerts."""
    clean = _strip_html(body) or snippet or ""
    tx_date = _parse_email_date(raw_dt)
    amt: Optional[float] = None
    merchant = "Card Spend"

    if card_id == "sbi_phonepe":
        m = re.search(r"Rs\.?\s*([0-9,]+(?:\.\d{1,2})?)\s+spent\s+on\s+your\s+SBI\s+Credit\s+Card.*?at\s+(.+?)\s+on\s+(\d{2}-\d{2}-\d{2,4})", clean, re.I)
        if not m:
            m = re.search(r"Rs\.?\s*([0-9,]+(?:\.\d{1,2})?)\s+spent\s+on\s+your\s+SBI\s+Credit\s+Card.*?at\s+([^\s]+(?:\s+[^\s]+){0,3})", snippet or clean, re.I)
        if not m:
            return None
        amt = _parse_money(m.group(1))
        merchant = m.group(2).strip(" .")
    elif card_id == "axis_airtel":
        if "reversed" in subject.lower():
            return None
        m_amt = re.search(r"Transaction Amount:\s*INR\s*([0-9,]+(?:\.\d{1,2})?)", clean, re.I)
        if not m_amt:
            m_amt = re.search(r"INR\s*([0-9,]+(?:\.\d{1,2})?)\s+spent", subject, re.I)
        if not m_amt:
            return None
        amt = _parse_money(m_amt.group(1))
        m_merch = re.search(r"Merchant Name:\s*(.+?)\s+Axis Bank Credit Card", clean, re.I)
        if m_merch:
            merchant = m_merch.group(1).strip()
    elif card_id == "federal_scapia":
        m_amt = re.search(r"Amount\s*(?:₹|Rs\.?|INR)\s*([0-9,]+(?:\.\d{1,2})?)", clean, re.I)
        if not m_amt:
            return None
        amt = _parse_money(m_amt.group(1))
        m_merch = re.search(r"Merchant\s+(.+?)(?:\s+Not you\?|\s+Head to Support|$)", clean, re.I)
        if m_merch:
            merchant = m_merch.group(1).strip()
    elif card_id == "idfc_millennia":
        m_amt = re.search(r"(?:INR|Rs\.?|₹)\s*([0-9,]+(?:\.\d{1,2})?)\s+(?:spent|debited)", clean, re.I)
        if not m_amt:
            return None
        amt = _parse_money(m_amt.group(1))
        m_merch = re.search(r"(?:at|towards)\s+([A-Za-z0-9 *._&-]{2,40})", clean, re.I)
        if m_merch:
            merchant = m_merch.group(1).strip()
    else:
        return None

    if amt is None or amt <= 0:
        return None
    return {
        "card_id": card_id,
        "date": tx_date,
        "amount": round(amt, 2),
        "merchant": merchant[:60],
        "subject": subject[:120],
    }


def sync_portfolio_cards(root_dir: Path = ROOT_DIR, progress_cb=None) -> Dict[str, Any]:
    """Sync Gmail transaction alerts for all catalog cards into portfolio_alerts_cache.json."""
    catalog_path = root_dir / "portfolio_catalog.json"
    cache_path = root_dir / "portfolio_alerts_cache.json"
    if not catalog_path.exists():
        return {"ok": False, "error": "portfolio_catalog.json missing"}

    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    service = alert_ingestion.build_service(root_dir)
    api = service.users().messages()

    cards = catalog.get("cards", [])
    cards_data: Dict[str, List[Dict[str, Any]]] = {}
    for idx, card in enumerate(cards, start=1):
        cid = card["id"]
        if progress_cb:
            progress_cb(cid, "running", idx, len(cards), 0)
        q = card.get("gmail_query")
        txs: List[Dict[str, Any]] = []
        if q:
            page_token = None
            ids: List[str] = []
            while True:
                kwargs: Dict[str, Any] = {"userId": "me", "q": q, "maxResults": 100}
                if page_token:
                    kwargs["pageToken"] = page_token
                res = api.list(**kwargs).execute()
                ids.extend(m["id"] for m in res.get("messages", []))
                page_token = res.get("nextPageToken")
                if not page_token or len(ids) >= 300:
                    break
            for mid in list(dict.fromkeys(ids)):
                msg = api.get(userId="me", id=mid, format="full").execute()
                hdrs = {h["name"].lower(): h["value"] for h in msg.get("payload", {}).get("headers", [])}
                body = alert_ingestion.decode_message_body(msg.get("payload", {})) or ""
                parsed = parse_card_alert(
                    cid,
                    hdrs.get("subject", ""),
                    body,
                    msg.get("snippet", ""),
                    hdrs.get("date", ""),
                )
                if parsed:
                    parsed["message_id"] = mid
                    txs.append(parsed)
        txs.sort(key=lambda x: (x.get("date", ""), x.get("message_id", "")), reverse=True)
        cards_data[cid] = txs
        if progress_cb:
            progress_cb(cid, "done", idx, len(cards), len(txs))

    payload = {
        "synced_at": datetime.now(IST).isoformat(),
        "cards": cards_data,
    }
    fd, tmp_name = tempfile.mkstemp(prefix=".portfolio_cache_", suffix=".tmp", dir=str(root_dir))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        os.replace(tmp_name, cache_path)
    finally:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)

    return {"ok": True, "synced_at": payload["synced_at"], "counts": {k: len(v) for k, v in cards_data.items()}}


def compute_portfolio_matrix(root_dir: Path = ROOT_DIR) -> Dict[str, Any]:
    """Build unified row data across all 7 active cards (3 deep engines + 4 inbox-synced cards)."""
    dcbm_dir = root_dir / "HDFC Diners Black Metal Statements"
    hsbc_dir = root_dir / "HSBC Live Plus Statements"
    icici_dir = root_dir / "ICICI Sapphiro Statements"

    for d in (dcbm_dir, hsbc_dir, icici_dir):
        if str(d) not in sys.path:
            sys.path.insert(0, str(d))

    import dcbm_engine
    import hsbc_engine
    import icici_engine

    importlib.reload(dcbm_engine)
    importlib.reload(hsbc_engine)
    importlib.reload(icici_engine)

    today_ist = datetime.now(IST).date()
    cur_month_prefix = today_ist.strftime("%Y-%m")

    dcbm = dcbm_engine.compute_all_dashboard_data(dcbm_dir, as_of=today_ist)
    hsbc = hsbc_engine.compute_hsbc_dashboard_data(hsbc_dir, today=today_ist)
    icici = icici_engine.compute_all_dashboard_data(icici_dir)

    rows: List[Dict[str, Any]] = []

    # 1. HDFC DCBM
    dcbm_ann = dcbm["milestones"]["annual_waiver"]
    dcbm_q = dcbm["milestones"]["quarterly"]
    dcbm_cap = dcbm["caps"]["calendar_month"]
    rows.append({
        "id": "hdfc_dcbm",
        "card_name": "Diners Black Metal",
        "last4": "2360",
        "bank": "HDFC",
        "sync_type": "Live",
        "annual_fee": int(dcbm_ann.get("fee_amount", 10000)),
        "fee_waived": bool(dcbm_ann.get("met", False)),
        "fee_display": "₹10,000 + GST",
        "waiver_display": "Waived @ ₹8L ✓" if dcbm_ann.get("met") else f"Waive @ ₹{int(dcbm_ann['target']/100000)}L",
        "renewal_date": dcbm_ann.get("period_end", "2027-06-24"),
        "renewal_days": int(dcbm_ann.get("days_left", 0)),
        "milestone_label": "₹4L / Qtr (10k RP)",
        "status_label": "Achieved ✓" if dcbm_q.get("met") else "In Progress",
        "status_pct": float(dcbm_q.get("progress", 0.0)),
        "status_detail": f"₹{dcbm_q.get('spend', 0):,.0f} spent",
        "base_rate": "3.33%",
        "base_note": "5 RP / ₹150",
        "accel_rate": "16.6%–33.3%",
        "accel_note": f"{dcbm_cap.get('remaining', 0):,} / 10k RP left" if dcbm_cap.get("remaining", 0) > 0 else "Dec 10k Capped",
        "has_headroom": dcbm_cap.get("remaining", 0) > 0,
        "best_use_case": "Uncapped 3.33% Offline / SmartBuy",
        "tracked_spend": round(dcbm_ann.get("spend", 0.0), 2),
        "month_spend": round(dcbm["monthly_history"][0]["total_spend"], 2) if dcbm.get("monthly_history") else 0.0,
        "tx_count": len(dcbm.get("transactions", [])),
        "switch_label": "HDFC Diners Club Black Metal",
    })

    # 2. HSBC Live+
    hsbc_fee = hsbc["fee_waiver"]
    hsbc_cap = hsbc["cashback_cap"]
    hsbc_waived = hsbc_fee["spent"] >= hsbc_fee["target"]
    rows.append({
        "id": "hsbc_live_plus",
        "card_name": "HSBC Live+",
        "last4": "8690",
        "bank": "HSBC",
        "sync_type": "Live",
        "annual_fee": int(hsbc_fee.get("annual_fee", 999)),
        "fee_waived": hsbc_waived,
        "fee_display": "₹999 + GST",
        "waiver_display": "Waived @ ₹2L ✓" if hsbc_waived else "Waive @ ₹2L",
        "renewal_date": "2027-06-28",
        "renewal_days": int(hsbc_fee.get("days_left", 0)),
        "milestone_label": "₹2L Annual Waiver",
        "status_label": "Waived ✓" if hsbc_waived else f"{hsbc_fee['percent']:.1f}%",
        "status_pct": float(hsbc_fee.get("percent", 0.0)),
        "status_detail": f"₹{hsbc_fee['remaining']:,.0f} left",
        "base_rate": "1.5%",
        "base_note": "Unlimited",
        "accel_rate": "10.0%",
        "accel_note": f"₹{hsbc_cap['remaining_cb']:,.0f} cb left",
        "has_headroom": hsbc_cap["remaining_cb"] > 0,
        "best_use_case": "Dining, Food & Grocery",
        "tracked_spend": round(hsbc["portfolio"]["lifetime_spend"], 2),
        "month_spend": round(sum(t["amount"] for t in hsbc["transactions"]["current_cycle"]), 2),
        "tx_count": len(hsbc["transactions"]["all"]),
        "switch_label": "HSBC Live+ Credit Card",
    })

    # 3. ICICI Sapphiro Dual
    icici_lounge = icici["gates"]["lounge"]
    icici_waiver = icici["gates"]["waiver"]
    rows.append({
        "id": "icici_sapphiro",
        "card_name": "Sapphiro Dual",
        "last4": "9009 / 9006",
        "bank": "ICICI",
        "sync_type": "Live",
        "annual_fee": 3500,
        "fee_waived": bool(icici_waiver.get("met", False)),
        "fee_display": "₹3,500 (or LTF)",
        "waiver_display": "Waived @ ₹6L ✓" if icici_waiver.get("met") else "Waive @ ₹6L",
        "renewal_date": "2027-07-31",
        "renewal_days": (date(2027, 7, 31) - today_ist).days,
        "milestone_label": "₹75k Qtr Lounge",
        "status_label": "Unlocked ✓" if icici_lounge.get("met") else f"{icici_lounge['pct']:.1f}%",
        "status_pct": float(icici_lounge.get("pct", 0.0)),
        "status_detail": "4 visits unlocked" if icici_lounge.get("met") else f"₹{icici_lounge['remaining']:,.0f} left",
        "base_rate": "0.5%–1.0%",
        "base_note": "2–4 RP / ₹100",
        "accel_rate": "BMS BOGO ✓",
        "accel_note": "Unlocked" if icici["gates"]["bms"]["met"] else "₹25k Qtr",
        "has_headroom": not icici_lounge.get("met"),
        "best_use_case": "ICICI Offers / BMS BOGO",
        "tracked_spend": round(icici["portfolio"]["eligible_fy"], 2),
        "month_spend": round(icici["portfolio"]["unbilled_total"], 2),
        "tx_count": len(icici.get("transactions", [])),
        "switch_label": "ICICI Sapphiro Dual (MC + Amex)",
    })

    # 4-7. Catalog + Inbox-synced cards
    catalog = json.loads((root_dir / "portfolio_catalog.json").read_text(encoding="utf-8")) if (root_dir / "portfolio_catalog.json").exists() else {"cards": []}
    cache = json.loads((root_dir / "portfolio_alerts_cache.json").read_text(encoding="utf-8")) if (root_dir / "portfolio_alerts_cache.json").exists() else {"cards": {}}
    cache_cards = cache.get("cards", {})

    recent_inbox_txs: List[Dict[str, Any]] = []
    for c in catalog.get("cards", []):
        cid = c["id"]
        txs = cache_cards.get(cid, [])
        total_spend = round(sum(float(t.get("amount", 0.0)) for t in txs), 2)
        month_spend = round(sum(float(t.get("amount", 0.0)) for t in txs if str(t.get("date", "")).startswith(cur_month_prefix)), 2)
        for t in txs[:10]:
            recent_inbox_txs.append({**t, "card_name": c["card_name"], "bank": c["bank"], "last4": c["last4"]})

        target = float(c.get("milestone_target", 0.0))
        basis = month_spend if c.get("milestone_kind") == "monthly" else total_spend
        pct = min(100.0, round((basis / target) * 100, 1)) if target > 0 else 0.0
        waiver_target = float(c.get("waiver_target", 0.0))
        fee_waived = (c.get("annual_fee", 0) == 0) or (waiver_target > 0 and total_spend >= waiver_target)

        if target > 0 and basis >= target:
            st_lbl = "Unlocked ✓"
            st_det = f"₹{basis:,.0f} spent"
        elif target > 0 and txs:
            st_lbl = f"{pct:.1f}%"
            st_det = f"₹{max(0.0, target - basis):,.0f} left"
        elif txs:
            st_lbl = "Synced"
            st_det = f"₹{total_spend:,.0f} ({len(txs)} txs)"
        else:
            st_lbl = "Ready"
            st_det = "Click Sync All"

        rows.append({
            "id": cid,
            "card_name": c["card_name"],
            "last4": c["last4"],
            "bank": c["bank"],
            "sync_type": "Inbox Sync" if txs else "Catalog",
            "annual_fee": int(c.get("annual_fee", 0)),
            "fee_waived": fee_waived,
            "fee_display": c["fee_display"],
            "waiver_display": c["waiver_display"],
            "renewal_date": c["renewal_date"],
            "renewal_days": None,
            "milestone_label": c["milestone_label"],
            "status_label": st_lbl,
            "status_pct": pct,
            "status_detail": st_det,
            "base_rate": c["base_rate"],
            "base_note": c["base_note"],
            "accel_rate": c["accel_rate"],
            "accel_note": c["accel_note"],
            "has_headroom": True,
            "best_use_case": c["best_use_case"],
            "tracked_spend": total_spend,
            "month_spend": month_spend,
            "tx_count": len(txs),
            "switch_label": None,
        })

    recent_inbox_txs.sort(key=lambda x: (x.get("date", ""), x.get("amount", 0)), reverse=True)
    return {
        "rows": rows,
        "synced_at": cache.get("synced_at"),
        "recent_inbox_txs": recent_inbox_txs,
    }
