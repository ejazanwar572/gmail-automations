#!/usr/bin/env python3
"""Deep engine for ICICI Bank Sapphiro Dual Credit Cards (Mastercard XX9009 & Amex XX9006).

Handles:
1. Decrypted ICICI statement PDF parsing (shared limit, dual-card transactions, refunds,
   and automatic correction of ICICI's 1/1.2 PDF glyph-scaling quirk).
2. Live Gmail transaction alert ingestion & 2-layer EMI detection (cross-matching
   Amazon Pay / Flipkart / ICICI No-Cost EMI & SmartEMI confirmations).
3. Financial Year & Card Anniversary Year (Aug 1 - Jul 31) tracking.
4. Quarterly unlock gates (BMS BOGO ₹25k, Lounge ₹75k), stepped Milestone Ladder
   (₹4L -> 4,000 RP up to ₹12L -> 20,000 RP), and Monthly Golf tracker.
"""

from __future__ import annotations

import base64
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import json
import os
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

from pypdf import PdfReader

CARD_DIR = Path(__file__).resolve().parent
ROOT_DIR = CARD_DIR.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import alert_ingestion

SHARED_CREDIT_LIMIT = 300000.0
BMS_QUARTERLY_TARGET = 25000.0
LOUNGE_QUARTERLY_TARGET = 75000.0
ANNUAL_MILESTONE_TARGET = 400000.0
ANNUAL_WAIVER_TARGET = 600000.0
RP_VALUE_INR = 0.25
MAX_MILESTONE_RP = 20000
GOLF_SPEND_PER_ROUND = 50000.0
GOLF_MAX_ROUNDS = 4

# Card activated Aug 1, 2025 (first statement Jul 16 - Aug 15, 2025)
ANNIVERSARY_MONTH = 8
ANNIVERSARY_DAY = 1

CARD_LABELS = {
    "9009": "MC ••9009",
    "9006": "AMEX ••9006",
}

EMI_PATTERN = re.compile(r"\b(EMI|PRINCIPAL|INTEREST|PROCESSING\s*FEE|SMARTEMI|CONVERSION)\b", re.IGNORECASE)
EXCLUDED_CAT_PATTERN = re.compile(
    r"\b(HPCL|BPCL|IOCL|INDIAN\s*OIL|BHARAT\s*PETROL|FUEL|PETROL|RENT|NOBROKER|PAYTM\s*WALLET|MOBIKWIK|GOVT|CHALLAN|TAX)\b",
    re.IGNORECASE,
)


def get_env_password(var_name: str = "ICICI_SAPPHIRO_PASSWORD", default: str = "mdej2812") -> str:
    """Load PDF password from environment or root .env file."""
    val = os.environ.get(var_name)
    if val:
        return val.strip().strip('"').strip("'")
    for candidate in (CARD_DIR / ".env", ROOT_DIR / ".env"):
        if candidate.exists():
            try:
                for line in candidate.read_text(encoding="utf-8").splitlines():
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        if k.strip() == var_name:
                            return v.strip().strip('"').strip("'")
            except Exception:
                pass
    return default


def _parse_money(raw: str) -> float:
    return float(raw.replace(",", "").strip())


def _parse_dmy(raw: str) -> str:
    return datetime.strptime(raw.strip(), "%d/%m/%Y").strftime("%Y-%m-%d")


def _clean_merchant(desc: str) -> str:
    """Strip trailing reward points integer from ICICI statement description."""
    cleaned = re.sub(r"\s+-?\d+$", "", desc.strip())
    return re.sub(r"\s+", " ", cleaned)


def _write_json(path: Path, payload: Any) -> None:
    """Atomically write JSON payload to ``path``."""
    tmp_path = path.with_suffix(f"{path.suffix}.tmp")
    tmp_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp_path, path)


def _is_emi_or_excluded(merchant: str, is_emi_flag: bool = False) -> Tuple[bool, bool]:
    """Return (is_emi, is_excluded_category)."""
    is_emi = is_emi_flag or bool(EMI_PATTERN.search(merchant))
    is_excl = bool(EXCLUDED_CAT_PATTERN.search(merchant))
    return is_emi, is_excl


def parse_statement_pdf(pdf_path: Path, password: Optional[str] = None) -> Dict[str, Any]:
    """Parse one ICICI Sapphiro statement PDF into structured metadata and transactions."""
    pwd = password or get_env_password()
    reader = PdfReader(str(pdf_path))
    if reader.is_encrypted:
        reader.decrypt(pwd)

    full_text = "\n".join((p.extract_text() or "") for p in reader.pages)
    page1_text = reader.pages[0].extract_text() or "" if reader.pages else full_text

    period_match = re.search(r"Statement period\s*:\s*([^\n]+)", page1_text)
    period_raw = period_match.group(1).strip() if period_match else ""
    period_start, period_end = None, None
    if " to " in period_raw:
        parts = period_raw.split(" to ", 1)
        for fmt in ("%B %d, %Y", "%b %d, %Y"):
            try:
                period_start = datetime.strptime(parts[0].strip(), fmt).strftime("%Y-%m-%d")
                period_end = datetime.strptime(parts[1].strip(), fmt).strftime("%Y-%m-%d")
                break
            except ValueError:
                continue

    summary_vals = {"previous_balance": 0.0, "purchases": 0.0, "cash_advances": 0.0, "payments": 0.0}
    lines = page1_text.splitlines()
    for i, line in enumerate(lines):
        if "Purchases / Charges" in line and i + 1 < len(lines):
            nums = re.findall(r"([0-9,]+\.\d{2}(?:\s+CR)?)", lines[i + 1])
            if len(nums) >= 4:
                summary_vals["previous_balance"] = _parse_money(nums[0].replace("CR", ""))
                summary_vals["purchases"] = _parse_money(nums[1].replace("CR", ""))
                summary_vals["cash_advances"] = _parse_money(nums[2].replace("CR", ""))
                summary_vals["payments"] = _parse_money(nums[3].replace("CR", ""))
            break

    credit_limit = SHARED_CREDIT_LIMIT
    available_credit = SHARED_CREDIT_LIMIT
    for i, line in enumerate(lines):
        if "Credit Limit (Including cash)" in line and i + 1 < len(lines):
            nums = re.findall(r"([0-9,]+\.\d{2})", lines[i + 1])
            if len(nums) >= 2:
                credit_limit = _parse_money(nums[0])
                available_credit = _parse_money(nums[1])
            break

    transactions: List[Dict[str, Any]] = []
    seen_keys = set()
    current_card = "9009"
    for line in lines:
        if "5241XXXXXXXX9009" in line or "XX9009" in line:
            current_card = "9009"
        elif "3747XXXXXXXX9006" in line or "XX9006" in line:
            current_card = "9006"

        m_tx = re.match(r"^(\d{2}/\d{2}/\d{4})\s+(\d+)\s+(.+?)\s+([0-9,]+\.\d{2})(\s+CR)?$", line.strip())
        if not m_tx:
            continue

        dt_raw, ser_no, desc_raw, amt_raw, cr_flag = m_tx.groups()
        iso_date = _parse_dmy(dt_raw)
        amount = _parse_money(amt_raw)
        is_credit = bool(cr_flag)
        desc = _clean_merchant(desc_raw)
        is_payment = "BBPS PAYMENT" in desc.upper() or "PAYMENT RECEIVED" in desc.upper()
        is_emi, is_excl = _is_emi_or_excluded(desc)

        dedup_key = (iso_date, ser_no, current_card)
        if dedup_key in seen_keys:
            continue
        seen_keys.add(dedup_key)

        transactions.append(
            {
                "date": iso_date,
                "serial_no": ser_no,
                "card_ending": current_card,
                "card_label": CARD_LABELS.get(current_card, current_card),
                "merchant": desc,
                "amount": amount,
                "is_credit": is_credit,
                "is_payment": is_payment,
                "is_emi": is_emi,
                "is_excluded": is_excl,
                "source": pdf_path.name,
            }
        )

    # Fix ICICI Oct/Nov 2026 PDF 1/1.2 glyph-scaling artifact by checking against authoritative summary header
    raw_debits = sum(t["amount"] for t in transactions if not t["is_credit"])
    raw_payments = sum(t["amount"] for t in transactions if t["is_payment"])
    scale_needed = False
    if summary_vals["purchases"] > 0 and raw_debits > 0:
        if abs((summary_vals["purchases"] / raw_debits) - 1.2) < 0.02:
            scale_needed = True
    elif summary_vals["payments"] > 0 and raw_payments > 0:
        if abs((summary_vals["payments"] / raw_payments) - 1.2) < 0.02:
            scale_needed = True

    if scale_needed:
        for t in transactions:
            t["amount"] = round(t["amount"] * 1.2, 2)

    return {
        "filename": pdf_path.name,
        "period_raw": period_raw,
        "period_start": period_start,
        "period_end": period_end,
        "credit_limit": credit_limit,
        "available_credit": available_credit,
        "summary": summary_vals,
        "transactions": transactions,
    }


def parse_all_statements(card_dir: Path = CARD_DIR) -> Dict[str, Any]:
    """Parse all statement PDFs in ``card_dir`` and persist ``statements_data.json``."""
    pdfs = sorted(card_dir.glob("*.pdf"))
    statements = [parse_statement_pdf(p) for p in pdfs]
    statements.sort(key=lambda s: s.get("period_end") or "")

    all_txs: List[Dict[str, Any]] = []
    for st_obj in statements:
        all_txs.extend(st_obj["transactions"])
    all_txs.sort(key=lambda t: (t["date"], t["serial_no"]), reverse=True)

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "statements_count": len(statements),
        "statements": [{k: v for k, v in s.items() if k != "transactions"} for s in statements],
        "transactions": all_txs,
    }
    _write_json(card_dir / "statements_data.json", payload)
    return payload


def _parse_alert_message(msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Extract structured alert fields from a Gmail message object."""
    headers = {h["name"].lower(): h["value"] for h in msg.get("payload", {}).get("headers", [])}
    snippet = msg.get("snippet", "")
    body = alert_ingestion.decode_message_body(msg.get("payload", {})) or snippet
    text = f"{snippet}\n{body}"

    m_amt = re.search(r"(?:INR|Rs\.?)\s*([0-9,]+(?:\.[0-9]{1,2})?)", text)
    if not m_amt:
        return None
    amount = _parse_money(m_amt.group(1))

    m_card = re.search(r"(?:Card\s+XX|ending\s+with\s+|card\s+)(?:[0-9xX]+)?(9009|9006)", text)
    card_ending = m_card.group(1) if m_card else "9009"

    m_info = re.search(r"Info:\s*([^.\n]+)", text)
    merchant = m_info.group(1).strip() if m_info else "ICICI Card Spend"

    tx_date = None
    m_dt = re.search(r"on\s+([A-Z][a-z]{2}\s+\d{1,2},\s+\d{4})", text)
    if m_dt:
        try:
            tx_date = datetime.strptime(m_dt.group(1), "%b %d, %Y").strftime("%Y-%m-%d")
        except ValueError:
            tx_date = None
    if not tx_date:
        raw_dt = headers.get("date", "")
        try:
            tx_date = parsedate_to_datetime(raw_dt).astimezone(timezone(timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d")
        except Exception:
            tx_date = date.today().isoformat()

    return {
        "message_id": msg["id"],
        "date": tx_date,
        "card_ending": card_ending,
        "card_label": CARD_LABELS.get(card_ending, card_ending),
        "merchant": re.sub(r"\s+", " ", merchant),
        "amount": amount,
        "is_emi": False,
        "emi_note": "",
    }


def _fetch_emi_signals(service: Any) -> List[Dict[str, Any]]:
    """Fetch merchant No-Cost EMI & ICICI SmartEMI confirmation emails for Layer-1 EMI detection."""
    emi_signals: List[Dict[str, Any]] = []
    queries = [
        'from:no-reply@amazonpay.in subject:"no cost EMI" after:2026/03/31',
        'from:icici ("EMI conversion" OR "SmartEMI" OR "EMI on Card" OR "Equated Monthly") after:2026/03/31',
    ]
    for q in queries:
        res = service.users().messages().list(userId="me", q=q, maxResults=50).execute()
        for m in res.get("messages", []):
            msg = service.users().messages().get(userId="me", id=m["id"], format="full").execute()
            headers = {h["name"].lower(): h["value"] for h in msg.get("payload", {}).get("headers", [])}
            body = alert_ingestion.decode_message_body(msg.get("payload", {})) or msg.get("snippet", "")

            m_amt = re.search(r"(?:Order Total|Amount|Principal)[^0-9]*([0-9,]+\.\d{2})", body, re.IGNORECASE)
            if not m_amt:
                m_amt = re.search(r"(?:₹|Rs\.?)\s*([0-9,]+\.\d{2})", body, re.IGNORECASE)
            if not m_amt:
                continue
            amount = _parse_money(m_amt.group(1))

            m_card = re.search(r"(?:ending\s+in|X+)\s*(9009|9006)", body, re.IGNORECASE)
            card_ending = m_card.group(1) if m_card else None

            raw_dt = headers.get("date", "")
            try:
                sig_date = parsedate_to_datetime(raw_dt).astimezone(timezone(timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d")
            except Exception:
                sig_date = ""

            m_tenure = re.search(r"x\s*(\d+)\s*m", body, re.IGNORECASE)
            tenure_str = f"{m_tenure.group(1)}m No-Cost EMI" if m_tenure else "EMI Order"

            emi_signals.append(
                {
                    "date": sig_date,
                    "card_ending": card_ending,
                    "amount": amount,
                    "note": tenure_str,
                }
            )
    return emi_signals


def sync_gmail_alerts(card_dir: Path = CARD_DIR) -> Dict[str, Any]:
    """Fetch ICICI transaction alerts, EMI confirmations, & new statement PDFs from Gmail."""
    service = alert_ingestion.build_service(ROOT_DIR)

    stmt_res = service.users().messages().list(
        userId="me",
        q='from:credit_cards@icici.bank.in subject:"Credit Card Statement" after:2026/03/01',
        maxResults=25,
    ).execute()
    for m in stmt_res.get("messages", []):
        msg = service.users().messages().get(userId="me", id=m["id"], format="full").execute()
        for part in msg.get("payload", {}).get("parts", []):
            fn = part.get("filename", "")
            if fn.endswith(".pdf"):
                target_pdf = card_dir / fn
                if not target_pdf.exists() and "attachmentId" in part.get("body", {}):
                    att = service.users().messages().attachments().get(
                        userId="me", messageId=m["id"], id=part["body"]["attachmentId"]
                    ).execute()
                    target_pdf.write_bytes(base64.urlsafe_b64decode(att["data"]))

    alert_res = service.users().messages().list(
        userId="me",
        q='from:credit_cards@icici.bank.in subject:"Transaction alert" after:2026/03/31',
        maxResults=200,
    ).execute()
    alerts: List[Dict[str, Any]] = []
    for m in alert_res.get("messages", []):
        msg = service.users().messages().get(userId="me", id=m["id"], format="full").execute()
        parsed = _parse_alert_message(msg)
        if parsed:
            alerts.append(parsed)

    # Layer-1 EMI cross-matching
    emi_signals = _fetch_emi_signals(service)
    for a in alerts:
        a_dt = date.fromisoformat(a["date"])
        for sig in emi_signals:
            if sig["card_ending"] and sig["card_ending"] != a["card_ending"]:
                continue
            if abs(sig["amount"] - a["amount"]) < 1.0:
                if not sig["date"] or abs((a_dt - date.fromisoformat(sig["date"])).days) <= 2:
                    a["is_emi"] = True
                    a["emi_note"] = sig["note"]
                    break

    alerts.sort(key=lambda a: (a["date"], a["message_id"]), reverse=True)
    sync_meta = {
        "last_synced": datetime.now(timezone(timedelta(hours=5, minutes=30))).isoformat(),
        "alert_count": len(alerts),
        "status": "ok",
    }
    alert_ingestion.atomic_write_cache(card_dir, alerts, sync_meta)
    parse_all_statements(card_dir)
    return sync_meta


def _load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _current_fy_bounds(ref_date: date) -> Tuple[date, date, str]:
    start_year = ref_date.year if ref_date.month >= 4 else ref_date.year - 1
    return date(start_year, 4, 1), date(start_year + 1, 3, 31), f"FY {start_year}-{str(start_year + 1)[2:]}"


def _anniversary_bounds(ref_date: date) -> Tuple[date, date, str]:
    if (ref_date.month, ref_date.day) >= (ANNIVERSARY_MONTH, ANNIVERSARY_DAY):
        start_yr = ref_date.year
    else:
        start_yr = ref_date.year - 1
    start_dt = date(start_yr, ANNIVERSARY_MONTH, ANNIVERSARY_DAY)
    end_dt = date(start_yr + 1, ANNIVERSARY_MONTH, ANNIVERSARY_DAY) - timedelta(days=1)
    return start_dt, end_dt, f"{start_dt.strftime('%b %Y')} – {end_dt.strftime('%b %Y')}"


def _calendar_quarter_bounds(ref_date: date) -> Tuple[date, date, str]:
    q = (ref_date.month - 1) // 3 + 1
    q_start_month = (q - 1) * 3 + 1
    q_end_month = q * 3
    q_end = date(ref_date.year, 12, 31) if q_end_month == 12 else date(ref_date.year, q_end_month + 1, 1) - timedelta(days=1)
    return date(ref_date.year, q_start_month, 1), q_end, f"Q{q} {ref_date.year}"


def compute_milestone_ladder(eligible_spend: float) -> Dict[str, Any]:
    """Compute ICICI Sapphiro stepped annual milestone RP (₹4L -> 4k RP; +₹1L -> +2k RP, cap 20k RP)."""
    tiers = []
    unlocked_rp = 0
    for idx, threshold in enumerate(range(400000, 1300000, 100000)):
        tier_rp = 4000 if idx == 0 else 2000
        cum_rp = min(MAX_MILESTONE_RP, 4000 + idx * 2000)
        achieved = eligible_spend >= threshold
        if achieved:
            unlocked_rp = cum_rp
        tiers.append(
            {
                "threshold": threshold,
                "label": f"₹{threshold // 100000}L",
                "tier_rp": tier_rp,
                "cumulative_rp": cum_rp,
                "value_inr": round(cum_rp * RP_VALUE_INR, 2),
                "achieved": achieved,
            }
        )

    next_tier = next((t for t in tiers if not t["achieved"]), None)
    return {
        "eligible_spend": round(eligible_spend, 2),
        "unlocked_rp": unlocked_rp,
        "unlocked_value_inr": round(unlocked_rp * RP_VALUE_INR, 2),
        "max_rp": MAX_MILESTONE_RP,
        "next_target": next_tier["threshold"] if next_tier else 1200000,
        "next_tier_rp": next_tier["cumulative_rp"] if next_tier else MAX_MILESTONE_RP,
        "remaining_to_next": round(max(0.0, (next_tier["threshold"] if next_tier else 1200000) - eligible_spend), 2),
        "pct_to_first": round(min(100.0, eligible_spend / ANNUAL_MILESTONE_TARGET * 100), 1),
        "tiers": tiers,
    }


def reconcile_transactions(
    statements_data: Dict[str, Any],
    alerts: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Reconcile settled statement rows with Gmail alerts, flagging EMIs and exclusions."""
    stmt_txs = statements_data.get("transactions", [])
    statements = statements_data.get("statements", [])
    latest_stmt_end = max((s.get("period_end") or "" for s in statements), default="")

    used_alert_ids = set()
    reconciled: List[Dict[str, Any]] = []

    for tx in stmt_txs:
        if tx.get("is_payment"):
            continue
        tx_dt = date.fromisoformat(tx["date"])
        if tx.get("is_credit"):
            reconciled.append(
                {
                    "date": tx["date"],
                    "card_ending": tx["card_ending"],
                    "card_label": tx["card_label"],
                    "merchant": tx["merchant"],
                    "gross_amount": 0.0,
                    "settled_amount": 0.0,
                    "discount_saved": 0.0,
                    "refund_amount": tx["amount"],
                    "net_amount": -tx["amount"],
                    "is_emi": False,
                    "eligible": True,
                    "status": "REFUNDED",
                    "billed": True,
                }
            )
            continue

        matched_alert = None
        for a in alerts:
            if a["message_id"] in used_alert_ids:
                continue
            if a["card_ending"] != tx["card_ending"]:
                continue
            a_dt = date.fromisoformat(a["date"])
            if abs((tx_dt - a_dt).days) <= 3:
                if abs(a["amount"] - tx["amount"]) < 0.5 or a["amount"] > tx["amount"]:
                    matched_alert = a
                    used_alert_ids.add(a["message_id"])
                    break

        gross_amt = matched_alert["amount"] if matched_alert else tx["amount"]
        discount = max(0.0, round(gross_amt - tx["amount"], 2))
        is_emi, is_excl = _is_emi_or_excluded(
            tx["merchant"],
            is_emi_flag=bool(tx.get("is_emi")) or bool(matched_alert and matched_alert.get("is_emi")),
        )
        eligible = not is_emi and not is_excl

        if is_emi:
            status = "EMI (EXCLUDED)"
        elif discount > 0.5:
            status = "DISCOUNTED"
        else:
            status = "SETTLED"

        reconciled.append(
            {
                "date": tx["date"],
                "card_ending": tx["card_ending"],
                "card_label": tx["card_label"],
                "merchant": tx["merchant"],
                "gross_amount": gross_amt,
                "settled_amount": tx["amount"],
                "discount_saved": discount,
                "refund_amount": 0.0,
                "net_amount": tx["amount"],
                "is_emi": is_emi,
                "eligible": eligible,
                "status": status,
                "billed": True,
            }
        )

    for a in alerts:
        if a["message_id"] in used_alert_ids:
            continue
        if latest_stmt_end and a["date"] <= latest_stmt_end:
            continue
        is_emi, is_excl = _is_emi_or_excluded(a["merchant"], is_emi_flag=bool(a.get("is_emi")))
        eligible = not is_emi and not is_excl
        status = "EMI (EXCLUDED)" if is_emi else "UNBILLED"
        merchant_label = f"{a['merchant']} ({a['emi_note']})" if is_emi and a.get("emi_note") else a["merchant"]

        reconciled.append(
            {
                "date": a["date"],
                "card_ending": a["card_ending"],
                "card_label": a["card_label"],
                "merchant": merchant_label,
                "gross_amount": a["amount"],
                "settled_amount": a["amount"],
                "discount_saved": 0.0,
                "refund_amount": 0.0,
                "net_amount": a["amount"],
                "is_emi": is_emi,
                "eligible": eligible,
                "status": status,
                "billed": False,
            }
        )

    reconciled.sort(key=lambda r: (r["date"], r["net_amount"]), reverse=True)
    return reconciled


def compute_all_dashboard_data(card_dir: Path = CARD_DIR, ref_date: Optional[date] = None) -> Dict[str, Any]:
    """Compute complete dashboard state for ICICI Sapphiro Dual UI."""
    today = ref_date or date.today()
    statements_data = _load_json(card_dir / "statements_data.json", {"statements": [], "transactions": []})
    alerts = _load_json(card_dir / "gmail_alerts.json", [])
    sync_meta = _load_json(card_dir / "sync_metadata.json", {"last_synced": datetime.now().isoformat(), "alert_count": len(alerts)})

    reconciled = reconcile_transactions(statements_data, alerts)
    fy_start, fy_end, fy_label = _current_fy_bounds(today)
    ann_start, ann_end, ann_label = _anniversary_bounds(today)
    q_start, q_end, q_label = _calendar_quarter_bounds(today)

    fy_txs = [t for t in reconciled if fy_start.isoformat() <= t["date"] <= fy_end.isoformat()]
    ann_txs = [t for t in reconciled if ann_start.isoformat() <= t["date"] <= ann_end.isoformat()]
    q_txs = [t for t in reconciled if q_start.isoformat() <= t["date"] <= q_end.isoformat()]

    gross_fy = round(sum(t["gross_amount"] for t in fy_txs), 2)
    discounts_fy = round(sum(t["discount_saved"] for t in fy_txs), 2)
    refunds_fy = round(sum(t["refund_amount"] for t in fy_txs), 2)
    settled_fy = round(sum(t["settled_amount"] for t in fy_txs), 2)
    net_fy = round(settled_fy - refunds_fy, 2)
    emi_fy = round(sum(t["net_amount"] for t in fy_txs if t["is_emi"]), 2)
    eligible_fy = round(sum(t["net_amount"] for t in fy_txs if t["eligible"]), 2)

    unbilled_txs = [t for t in fy_txs if not t["billed"]]
    unbilled_total = round(sum(t["net_amount"] for t in unbilled_txs), 2)

    amex_net = round(sum(t["net_amount"] for t in fy_txs if t["card_ending"] == "9006"), 2)
    mc_net = round(sum(t["net_amount"] for t in fy_txs if t["card_ending"] == "9009"), 2)

    # Quarterly & Anniversary eligible spend exclude EMI and excluded MCCs
    q_eligible_spend = round(max(0.0, sum(t["net_amount"] for t in q_txs if t["eligible"])), 2)
    ann_eligible_spend = round(max(0.0, sum(t["net_amount"] for t in ann_txs if t["eligible"])), 2)

    # Golf privilege based on previous calendar month eligible spend
    prev_month_end = date(today.year, today.month, 1) - timedelta(days=1)
    prev_ym = prev_month_end.strftime("%Y-%m")
    prev_month_eligible = round(
        max(0.0, sum(t["net_amount"] for t in reconciled if t["date"].startswith(prev_ym) and t["eligible"])), 2
    )
    golf_rounds = min(GOLF_MAX_ROUNDS, int(prev_month_eligible // GOLF_SPEND_PER_ROUND))

    monthly_map: Dict[str, Dict[str, Any]] = {}
    for t in fy_txs:
        ym = t["date"][:7]
        if ym not in monthly_map:
            dt_obj = datetime.strptime(ym, "%Y-%m")
            monthly_map[ym] = {
                "year": dt_obj.year,
                "month": dt_obj.month,
                "label": dt_obj.strftime("%B %Y"),
                "gross": 0.0,
                "discounts": 0.0,
                "refunds": 0.0,
                "emi_excluded": 0.0,
                "net_spend": 0.0,
                "eligible_spend": 0.0,
                "amex_spend": 0.0,
                "mc_spend": 0.0,
                "tx_count": 0,
                "transactions": [],
            }
        bucket = monthly_map[ym]
        bucket["gross"] = round(bucket["gross"] + t["gross_amount"], 2)
        bucket["discounts"] = round(bucket["discounts"] + t["discount_saved"], 2)
        bucket["refunds"] = round(bucket["refunds"] + t["refund_amount"], 2)
        if t["is_emi"]:
            bucket["emi_excluded"] = round(bucket["emi_excluded"] + t["net_amount"], 2)
        bucket["net_spend"] = round(bucket["net_spend"] + t["net_amount"], 2)
        if t["eligible"]:
            bucket["eligible_spend"] = round(bucket["eligible_spend"] + t["net_amount"], 2)
        if t["card_ending"] == "9006":
            bucket["amex_spend"] = round(bucket["amex_spend"] + t["net_amount"], 2)
        else:
            bucket["mc_spend"] = round(bucket["mc_spend"] + t["net_amount"], 2)
        bucket["tx_count"] += 1
        bucket["transactions"].append(t)

    monthly_history = [monthly_map[k] for k in sorted(monthly_map.keys(), reverse=True)]

    stmts = statements_data.get("statements", [])
    credit_limit = stmts[-1]["credit_limit"] if stmts else SHARED_CREDIT_LIMIT
    available_credit = round(max(0.0, credit_limit - unbilled_total), 2)
    utilization_pct = round((unbilled_total / credit_limit * 100), 1) if credit_limit > 0 else 0.0

    milestone_ladder = compute_milestone_ladder(ann_eligible_spend)

    return {
        "fy_label": fy_label,
        "anniversary_label": ann_label,
        "q_label": q_label,
        "q_days_left": max(0, (q_end - today).days),
        "sync_metadata": sync_meta,
        "portfolio": {
            "credit_limit": credit_limit,
            "available_credit": available_credit,
            "utilization_pct": utilization_pct,
            "gross_fy": gross_fy,
            "discounts_fy": discounts_fy,
            "refunds_fy": refunds_fy,
            "settled_fy": settled_fy,
            "net_fy": net_fy,
            "emi_fy": emi_fy,
            "eligible_fy": eligible_fy,
            "unbilled_total": unbilled_total,
            "amex_net": amex_net,
            "mc_net": mc_net,
            "amex_pct": round((amex_net / net_fy * 100), 1) if net_fy > 0 else 0.0,
            "mc_pct": round((mc_net / net_fy * 100), 1) if net_fy > 0 else 0.0,
        },
        "gates": {
            "bms": {
                "spend": q_eligible_spend,
                "target": BMS_QUARTERLY_TARGET,
                "pct": round(min(100.0, q_eligible_spend / BMS_QUARTERLY_TARGET * 100), 1),
                "remaining": round(max(0.0, BMS_QUARTERLY_TARGET - q_eligible_spend), 2),
                "met": q_eligible_spend >= BMS_QUARTERLY_TARGET,
            },
            "lounge": {
                "spend": q_eligible_spend,
                "target": LOUNGE_QUARTERLY_TARGET,
                "pct": round(min(100.0, q_eligible_spend / LOUNGE_QUARTERLY_TARGET * 100), 1),
                "remaining": round(max(0.0, LOUNGE_QUARTERLY_TARGET - q_eligible_spend), 2),
                "met": q_eligible_spend >= LOUNGE_QUARTERLY_TARGET,
            },
            "golf": {
                "prev_month": prev_month_end.strftime("%b %Y"),
                "prev_month_spend": prev_month_eligible,
                "rounds_unlocked": golf_rounds,
                "max_rounds": GOLF_MAX_ROUNDS,
            },
            "milestone": milestone_ladder,
            "waiver": {
                "spend": ann_eligible_spend,
                "target": ANNUAL_WAIVER_TARGET,
                "pct": round(min(100.0, ann_eligible_spend / ANNUAL_WAIVER_TARGET * 100), 1),
                "remaining": round(max(0.0, ANNUAL_WAIVER_TARGET - ann_eligible_spend), 2),
                "met": ann_eligible_spend >= ANNUAL_WAIVER_TARGET,
            },
        },
        "monthly_history": monthly_history,
        "transactions": fy_txs,
    }


def trigger_live_sync(card_dir: Path = CARD_DIR) -> Dict[str, Any]:
    """Run live Gmail sync + statement refresh + summary write."""
    meta = sync_gmail_alerts(card_dir)
    summary = compute_all_dashboard_data(card_dir)
    _write_json(card_dir / "dashboard_summary.json", summary)
    return meta
