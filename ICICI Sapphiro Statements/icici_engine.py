#!/usr/bin/env python3
"""Deep engine for ICICI Bank Sapphiro Dual Credit Cards (Mastercard XX9009 & Amex XX9006).

Handles:
1. Decrypted ICICI statement PDF parsing (shared limit, dual-card transactions, refunds).
2. Live Gmail transaction alert ingestion via shared ``alert_ingestion`` module.
3. Alert-to-statement reconciliation (detecting merchant instant discounts & refunds).
4. FY 2026-27 spend tracking, quarterly unlock gates (BMS BOGO ₹25k, Lounge ₹75k),
   and annual fee waiver / milestone computation.
"""

from __future__ import annotations

import base64
from dataclasses import dataclass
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

CARD_LABELS = {
    "9009": "MC ••9009",
    "9006": "AMEX ••9006",
}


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

    # Parse Summary Header values: Previous Balance, Purchases / Charges, Cash Advances, Payments / Credits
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

    # Extract Credit Limit & Available Credit
    credit_limit = SHARED_CREDIT_LIMIT
    available_credit = SHARED_CREDIT_LIMIT
    for i, line in enumerate(lines):
        if "Credit Limit (Including cash)" in line and i + 1 < len(lines):
            nums = re.findall(r"([0-9,]+\.\d{2})", lines[i + 1])
            if len(nums) >= 2:
                credit_limit = _parse_money(nums[0])
                available_credit = _parse_money(nums[1])
            break

    # Extract itemized transactions on Page 1 (ignoring obfuscated duplicate table rows)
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
                "source": pdf_path.name,
            }
        )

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


def _write_json(path: Path, payload: Any) -> None:
    """Atomically write JSON payload to ``path``."""
    tmp_path = path.with_suffix(f"{path.suffix}.tmp")
    tmp_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp_path, path)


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

    # Prefer transaction date mentioned in body ("on Nov 29, 2026") over email Date header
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
    }


def sync_gmail_alerts(card_dir: Path = CARD_DIR) -> Dict[str, Any]:
    """Fetch ICICI transaction alerts & new statement PDFs from Gmail."""
    service = alert_ingestion.build_service(ROOT_DIR)

    # 1. Download any missing ICICI statement PDFs from 2026 onwards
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

    # 2. Fetch all transaction alerts from FY 2026-27 onwards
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

    alerts.sort(key=lambda a: (a["date"], a["message_id"]), reverse=True)
    sync_meta = {
        "last_synced": datetime.now(timezone(timedelta(hours=5, minutes=30))).isoformat(),
        "alert_count": len(alerts),
        "status": "ok",
    }
    alert_ingestion.atomic_write_cache(card_dir, alerts, sync_meta)

    # 3. Refresh statements_data.json
    parse_all_statements(card_dir)
    return sync_meta


def _load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _current_fy_bounds(ref_date: date) -> Tuple[date, date, str]:
    start_year = ref_date.year if ref_date.month >= 4 else ref_date.year - 1
    return date(start_year, 4, 1), date(start_year + 1, 3, 31), f"FY {start_year}-{str(start_year + 1)[2:]}"


def _calendar_quarter_bounds(ref_date: date) -> Tuple[date, date, str]:
    q = (ref_date.month - 1) // 3 + 1
    q_start_month = (q - 1) * 3 + 1
    q_end_month = q * 3
    if q_end_month == 12:
        q_end = date(ref_date.year, 12, 31)
    else:
        q_end = date(ref_date.year, q_end_month + 1, 1) - timedelta(days=1)
    return date(ref_date.year, q_start_month, 1), q_end, f"Q{q} {ref_date.year}"


def reconcile_transactions(
    statements_data: Dict[str, Any],
    alerts: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Reconcile settled statement rows with Gmail alerts to expose discounts, refunds, and unbilled spends."""
    stmt_txs = statements_data.get("transactions", [])
    statements = statements_data.get("statements", [])
    latest_stmt_end = max((s.get("period_end") or "" for s in statements), default="")

    used_alert_ids = set()
    reconciled: List[Dict[str, Any]] = []

    # 1. Process all non-payment statement rows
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
                    "status": "REFUNDED",
                    "billed": True,
                }
            )
            continue

        # Match to Gmail alert by card + date proximity (+/- 3 days)
        matched_alert = None
        for a in alerts:
            if a["message_id"] in used_alert_ids:
                continue
            if a["card_ending"] != tx["card_ending"]:
                continue
            a_dt = date.fromisoformat(a["date"])
            if abs((tx_dt - a_dt).days) <= 3:
                if abs(a["amount"] - tx["amount"]) < 0.01 or a["amount"] > tx["amount"]:
                    matched_alert = a
                    used_alert_ids.add(a["message_id"])
                    break

        gross_amt = matched_alert["amount"] if matched_alert else tx["amount"]
        discount = max(0.0, round(gross_amt - tx["amount"], 2))
        status = "DISCOUNTED" if discount > 0.5 else "SETTLED"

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
                "status": status,
                "billed": True,
            }
        )

    # 2. Collapse zero-net ₹2 auth reversals cleanly if desired, and append UNBILLED alerts
    for a in alerts:
        if a["message_id"] in used_alert_ids:
            continue
        if latest_stmt_end and a["date"] <= latest_stmt_end:
            continue
        reconciled.append(
            {
                "date": a["date"],
                "card_ending": a["card_ending"],
                "card_label": a["card_label"],
                "merchant": a["merchant"],
                "gross_amount": a["amount"],
                "settled_amount": a["amount"],
                "discount_saved": 0.0,
                "refund_amount": 0.0,
                "net_amount": a["amount"],
                "status": "UNBILLED",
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
    q_start, q_end, q_label = _calendar_quarter_bounds(today)

    fy_txs = [t for t in reconciled if fy_start.isoformat() <= t["date"] <= fy_end.isoformat()]
    q_txs = [t for t in reconciled if q_start.isoformat() <= t["date"] <= q_end.isoformat()]

    gross_fy = round(sum(t["gross_amount"] for t in fy_txs), 2)
    discounts_fy = round(sum(t["discount_saved"] for t in fy_txs), 2)
    refunds_fy = round(sum(t["refund_amount"] for t in fy_txs), 2)
    settled_fy = round(sum(t["settled_amount"] for t in fy_txs), 2)
    net_fy = round(settled_fy - refunds_fy, 2)

    unbilled_txs = [t for t in fy_txs if not t["billed"]]
    unbilled_total = round(sum(t["net_amount"] for t in unbilled_txs), 2)

    amex_net = round(sum(t["net_amount"] for t in fy_txs if t["card_ending"] == "9006"), 2)
    mc_net = round(sum(t["net_amount"] for t in fy_txs if t["card_ending"] == "9009"), 2)

    q_spend = round(max(0.0, sum(t["net_amount"] for t in q_txs)), 2)

    # Monthly history breakdown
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
                "net_spend": 0.0,
                "amex_spend": 0.0,
                "mc_spend": 0.0,
                "tx_count": 0,
                "transactions": [],
            }
        bucket = monthly_map[ym]
        bucket["gross"] = round(bucket["gross"] + t["gross_amount"], 2)
        bucket["discounts"] = round(bucket["discounts"] + t["discount_saved"], 2)
        bucket["refunds"] = round(bucket["refunds"] + t["refund_amount"], 2)
        bucket["net_spend"] = round(bucket["net_spend"] + t["net_amount"], 2)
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

    # Estimated base reward points (2 RP/₹100 MC, 4 RP/₹100 Amex roughly)
    discount_rate_pct = round((discounts_fy / gross_fy * 100), 2) if gross_fy > 0 else 0.0

    return {
        "fy_label": fy_label,
        "q_label": q_label,
        "q_days_left": max(0, (q_end - today).days),
        "sync_metadata": sync_meta,
        "portfolio": {
            "credit_limit": credit_limit,
            "available_credit": available_credit,
            "utilization_pct": utilization_pct,
            "gross_fy": gross_fy,
            "discounts_fy": discounts_fy,
            "discount_rate_pct": discount_rate_pct,
            "refunds_fy": refunds_fy,
            "settled_fy": settled_fy,
            "net_fy": net_fy,
            "unbilled_total": unbilled_total,
            "amex_net": amex_net,
            "mc_net": mc_net,
            "amex_pct": round((amex_net / net_fy * 100), 1) if net_fy > 0 else 0.0,
            "mc_pct": round((mc_net / net_fy * 100), 1) if net_fy > 0 else 0.0,
        },
        "gates": {
            "bms": {
                "spend": q_spend,
                "target": BMS_QUARTERLY_TARGET,
                "pct": round(min(100.0, q_spend / BMS_QUARTERLY_TARGET * 100), 1),
                "remaining": round(max(0.0, BMS_QUARTERLY_TARGET - q_spend), 2),
                "met": q_spend >= BMS_QUARTERLY_TARGET,
            },
            "lounge": {
                "spend": q_spend,
                "target": LOUNGE_QUARTERLY_TARGET,
                "pct": round(min(100.0, q_spend / LOUNGE_QUARTERLY_TARGET * 100), 1),
                "remaining": round(max(0.0, LOUNGE_QUARTERLY_TARGET - q_spend), 2),
                "met": q_spend >= LOUNGE_QUARTERLY_TARGET,
            },
            "milestone": {
                "spend": net_fy,
                "target": ANNUAL_MILESTONE_TARGET,
                "pct": round(min(100.0, net_fy / ANNUAL_MILESTONE_TARGET * 100), 1),
                "remaining": round(max(0.0, ANNUAL_MILESTONE_TARGET - net_fy), 2),
                "met": net_fy >= ANNUAL_MILESTONE_TARGET,
            },
            "waiver": {
                "spend": net_fy,
                "target": ANNUAL_WAIVER_TARGET,
                "pct": round(min(100.0, net_fy / ANNUAL_WAIVER_TARGET * 100), 1),
                "remaining": round(max(0.0, ANNUAL_WAIVER_TARGET - net_fy), 2),
                "met": net_fy >= ANNUAL_WAIVER_TARGET,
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
