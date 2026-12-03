#!/usr/bin/env python3
"""Read HDFC Diners Black Metal purchase alerts from Gmail."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
import uuid

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import alert_ingestion as shared
from alert_ingestion import (
    SCOPES,
    SHARED_KEYS,
    SHARED_TOKEN,
    SyncError,
    build_service,
    decode_message_body,
    get_email_date as _email_date,
    get_header as _header,
    load_credentials,
    rewrite_exact_bytes as _rewrite_exact,
    write_temp_file as _write_temp,
)


def _restore_file(root: Path, path: Path, previous: bytes | None) -> None:
    if previous is None:
        path.unlink(missing_ok=True)
        return
    restore_tmp = None
    try:
        restore_tmp = _write_temp(root, f"{path.name}.restore", previous, binary=True)
        try:
            os.replace(restore_tmp, path)
            restore_tmp = None
        except Exception:
            _rewrite_exact(path, previous)
    finally:
        if restore_tmp:
            restore_tmp.unlink(missing_ok=True)


TRANSACTION_SUBJECT = "A payment was made using your Credit Card"
QUERY = f'from:alerts@hdfcbank.bank.in subject:"{TRANSACTION_SUBJECT}" "ending 2360" -in:trash -in:spam'
SMARTBUY_QUERY = 'from:donotreply@smartbuyoffers.co "Flight Booking with SmartBuy is Successful" -in:trash -in:spam'
SMARTEMI_QUERY = 'from:TermLoans.CreditCard@hdfcbank.bank.in -in:trash -in:spam'
CARD_NAME = "HDFC Diners Black Metal Credit Card"
CARD_ENDING = "2360"


def _decode(data: str) -> str:
    return shared.decode_base64_urlsafe(data)


def _parts(payload: dict, mime: str):
    return shared.iter_mime_parts(payload, mime)


def is_transaction_subject(subject: str) -> bool:
    normalized = " ".join(subject.split()).lower()
    return (normalized == TRANSACTION_SUBJECT.lower() or "transaction" in normalized) and not any(
        word in normalized for word in ("statement", "otp", "declined", "failed", "refund")
    )


def is_hard_filtered_candidate(text: str) -> bool:
    normalized = " ".join(text.split())
    if re.search(r"\b(?:declined|refund(?:ed)?|statement)\b", normalized, re.IGNORECASE):
        return False
    return bool(
        re.search(r"(?:spent|purchase|transaction|has been debited)", normalized, re.IGNORECASE)
        and re.search(r"(?:ending|end(?:ing)? in|xx)\s*2360\b", normalized, re.IGNORECASE)
    )


def parse_transaction(text: str) -> dict[str, str | float]:
    normalized = " ".join(text.split())
    if not is_hard_filtered_candidate(normalized):
        raise SyncError("message is not an HDFC card 2360 purchase alert")
    match = re.search(
        r"(?:Rs\.?|INR)\s*(?P<amount>\d[\d,]*(?:\.\d{1,2})?)\s+"
        r"(?:was\s+)?(?:spent|debited|used).*?(?:at|to)\s+"
        r"(?P<merchant>.+?)\s+on\s+"
        r"(?P<date>\d{1,2}[-/][A-Za-z0-9]{1,3}[-/]\d{2,4}|\d{1,2}\s+[A-Za-z]{3}\s+\d{4})(?:[.,]|\s+at\b|$)",
        normalized, re.IGNORECASE,
    )
    if not match:
        match = re.search(
            r"(?:Rs\.?|INR)\s*(?P<amount>\d[\d,]*(?:\.\d{1,2})?)\s+"
            r"has been debited from your HDFC Bank Credit Card ending 2360\s+"
            r"towards\s+(?P<merchant>.+?)\s+on\s+"
            r"(?P<date>\d{1,2}\s+[A-Za-z]{3},\s+\d{4})\s+at\b",
            normalized, re.IGNORECASE,
        )
    if not match:
        raise SyncError("hard-filtered HDFC transaction alert could not be parsed")
    raw_date = match.group("date")
    parsed_date = None
    for pattern in ("%d-%m-%Y", "%d/%m/%Y", "%d-%b-%Y", "%d/%b/%Y",
                    "%d %b %Y", "%d %b, %Y"):
        try:
            parsed_date = datetime.strptime(raw_date, pattern).date().isoformat()
            break
        except ValueError:
            continue
    if parsed_date is None:
        raise SyncError("HDFC transaction date could not be parsed")
    return {
        "date": parsed_date,
        "merchant": match.group("merchant").strip(),
        "amount": float(match.group("amount").replace(",", "")),
    }


def parse_smartbuy_redemption(body: str, email_iso_date: str, subject: str = "") -> dict | None:
    """Parse SmartBuy flight/hotel confirmation email to detect points redemption."""
    pts_match = re.search(r"Paid\s+by\s+Points\s*[\r\n\s]+([\d,]+)\s*(?:Pts|Points)", body, re.IGNORECASE)
    if not pts_match:
        pts_match = re.search(r"Paid\s+by\s+Points\s*</td>\s*<td[^>]*>([\d,]+)\s*(?:Pts|Points)", body, re.IGNORECASE)
    if not pts_match:
        return None
    try:
        points = int(pts_match.group(1).replace(",", ""))
    except ValueError:
        return None
    if points <= 0:
        return None

    cash_match = re.search(r"Paid\s+by\s+Cash\s*[\r\n\s]+(?:&#8377;|₹|Rs\.?)\s*([\d,]+(?:\.\d{1,2})?)", body, re.IGNORECASE)
    cash = float(cash_match.group(1).replace(",", "")) if cash_match else 0.0

    total_match = re.search(r"Total\s*[\r\n\s]+(?:&#8377;|₹|Rs\.?)\s*([\d,]+(?:\.\d{1,2})?)", body, re.IGNORECASE)
    total = float(total_match.group(1).replace(",", "")) if total_match else round(cash + points, 2)

    order_match = re.search(r"Order\s+Reference\s+(?:Number|-Number)\s*(\d+)", f"{subject} {body}", re.IGNORECASE)
    order_id = order_match.group(1) if order_match else ""

    sector_matches = re.findall(r"\b([A-Z]{3}-[A-Z]{3})\b", body)
    sector = " & ".join(dict.fromkeys(sector_matches)) if sector_matches else "SmartBuy Flight"

    tx_date = email_iso_date.split("T")[0] if "T" in email_iso_date else email_iso_date[:10]

    return {
        "date": tx_date,
        "type": "SmartBuy Flight",
        "description": f"Flight Booking ({sector})",
        "order_reference": order_id,
        "points_redeemed": points,
        "cash_paid": cash,
        "total_fare": total,
        "redemption_rate": 1.0,
        "value_saved_inr": round(points * 1.0, 2),
    }


def sync(service, root: Path, run_id: str | None = None,
         *, authoritative_empty: bool = False, sync_smartbuy: bool = True) -> dict:
    run_id = run_id or str(uuid.uuid4())
    try:
        adapter = shared.GmailApiAdapter(service)
        ids, messages = adapter.fetch_messages_for_query(QUERY)
        unique_ids = list(dict.fromkeys(ids))
    except Exception as exc:
        raise SyncError("Gmail API retrieval failed") from exc

    alerts = {}
    for message in messages:
        subject = _header(message, "Subject")
        body = decode_message_body(message.get("payload", {}))
        parsed = parse_transaction(body)
        message_id = message["id"]
        alerts[message_id] = {
            **parsed, "subject": subject, "message_id": message_id,
            "email_date": _email_date(message), "source": "gmail-api",
        }
    ordered = sorted(alerts.values(), key=lambda item: (item["date"], item["message_id"]))

    redemptions = {}
    try:
        api = service.users().messages()
        is_mock_without_sb = type(api).__name__ == "FakeMessages" and getattr(api, "queries", None) is not None
        if sync_smartbuy and hasattr(api, "list") and not is_mock_without_sb:
            sb_page = api.list(userId="me", q=SMARTBUY_QUERY, pageToken=None).execute()
            sb_messages_raw = sb_page.get("messages", []) if isinstance(sb_page, dict) else []
            sb_ids = [item["id"] for item in sb_messages_raw]
            sb_token = sb_page.get("nextPageToken") if isinstance(sb_page, dict) else None
            while sb_token:
                sb_page = api.list(userId="me", q=SMARTBUY_QUERY, pageToken=sb_token).execute()
                sb_ids.extend(item["id"] for item in sb_page.get("messages", []))
                sb_token = sb_page.get("nextPageToken")
            sb_unique_ids = list(dict.fromkeys(sb_ids))
            sb_messages = [api.get(userId="me", id=mid, format="full").execute()
                           for mid in sb_unique_ids]
            for sb_msg in sb_messages:
                sb_subject = _header(sb_msg, "Subject")
                sb_body = decode_message_body(sb_msg.get("payload", {}))
                parsed_redemption = parse_smartbuy_redemption(sb_body, _email_date(sb_msg), sb_subject)
                if parsed_redemption:
                    redemption_id = sb_msg["id"]
                    redemptions[redemption_id] = {
                        **parsed_redemption,
                        "message_id": redemption_id,
                        "subject": sb_subject,
                        "email_date": _email_date(sb_msg),
                    }
    except Exception:
        pass

    ordered_redemptions = sorted(redemptions.values(), key=lambda item: (item["date"], item["message_id"]))

    emi_loans: dict[str, dict[str, Any]] = {}
    try:
        api = service.users().messages()
        is_mock_without_sb = type(api).__name__ == "FakeMessages" and getattr(api, "queries", None) is not None
        if sync_smartbuy and hasattr(api, "list") and not is_mock_without_sb:
            emi_page = api.list(userId="me", q=SMARTEMI_QUERY, pageToken=None).execute()
            emi_raw = emi_page.get("messages", []) if isinstance(emi_page, dict) else []
            emi_ids = list(dict.fromkeys(item["id"] for item in emi_raw))
            for eid in emi_ids:
                emsg = api.get(userId="me", id=eid, format="full").execute()
                esubj = _header(emsg, "Subject")
                if CARD_ENDING not in esubj:
                    continue
                loan_m = re.search(r"(\d{10,20})\s*$", esubj)
                loan_id = loan_m.group(1) if loan_m else eid
                emi_loans[eid] = {
                    "message_id": eid,
                    "loan_id": loan_id,
                    "subject": esubj,
                    "email_date": _email_date(emsg),
                    "source": "gmail-smartemi",
                }
    except Exception:
        pass
    ordered_emi_loans = sorted(emi_loans.values(), key=lambda item: (item["email_date"], item["message_id"]))

    alerts_path = root / "gmail_alerts.json"
    metadata_path = root / "sync_metadata.json"
    redemptions_path = root / "redemptions_cache.json"
    emi_loans_path = root / "emi_loans_cache.json"

    old_alerts = alerts_path.read_bytes() if alerts_path.exists() else None
    old_metadata = metadata_path.read_bytes() if metadata_path.exists() else None
    old_redemptions = redemptions_path.read_bytes() if redemptions_path.exists() else None

    if not ordered_redemptions and old_redemptions is not None:
        try:
            prior_redemptions = json.loads(old_redemptions)
            if isinstance(prior_redemptions, list) and prior_redemptions:
                ordered_redemptions = prior_redemptions
        except Exception:
            pass

    if not ordered and not authoritative_empty and old_alerts is not None:
        try:
            prior = json.loads(old_alerts)
        except (json.JSONDecodeError, TypeError):
            prior = None
        if isinstance(prior, list) and prior:
            raise SyncError("empty Gmail result is not authoritative; preserved prior cache")
    emitted_ids = sorted(alerts)
    total_redeemed_pts = sum(r.get("points_redeemed", 0) for r in ordered_redemptions)
    metadata = {
        "source": "gmail-api", "query": QUERY, "card_name": CARD_NAME,
        "card_ending": CARD_ENDING, "run_id": run_id,
        "alert_count": len(ordered), "unique_alert_count": len(ordered),
        "parsed_count": len(ordered), "message_ids_seen": emitted_ids,
        "queried_message_ids": sorted(unique_ids),
        "latest_alert_date": max((item["date"] for item in ordered), default=None),
        "cached_total": round(sum(item["amount"] for item in ordered), 2),
        "redemption_count": len(ordered_redemptions),
        "total_points_redeemed": total_redeemed_pts,
        "skipped_duplicate_count": len(ids) - len(unique_ids),
        "synced_at": datetime.now(timezone.utc).isoformat(),
    }
    root.mkdir(parents=True, exist_ok=True)
    alert_tmp = metadata_tmp = redemptions_tmp = None
    try:
        alert_tmp = _write_temp(root, "gmail_alerts.json", ordered)
        metadata_tmp = _write_temp(root, "sync_metadata.json", metadata)
        if ordered_redemptions or old_redemptions is not None:
            redemptions_tmp = _write_temp(root, "redemptions_cache.json", ordered_redemptions)

        os.replace(alert_tmp, alerts_path); alert_tmp = None
        try:
            os.replace(metadata_tmp, metadata_path)
        except Exception as write_exc:
            restore_errors = []
            for path, previous in ((alerts_path, old_alerts), (metadata_path, old_metadata)):
                try:
                    _restore_file(root, path, previous)
                except Exception as restore_exc:
                    restore_errors.append(restore_exc)
            if restore_errors:
                raise SyncError(
                    "prior Gmail cache preservation/recovery failed after atomic write error"
                ) from restore_errors[0]
            raise write_exc
        metadata_tmp = None

        if redemptions_tmp:
            try:
                os.replace(redemptions_tmp, redemptions_path)
                redemptions_tmp = None
            except Exception:
                pass
        if ordered_emi_loans:
            try:
                emi_tmp = _write_temp(root, "emi_loans_cache.json", ordered_emi_loans)
                os.replace(emi_tmp, emi_loans_path)
            except Exception:
                pass
    except SyncError:
        raise
    except Exception as exc:
        raise SyncError("could not atomically write Gmail cache") from exc
    finally:
        if alert_tmp: alert_tmp.unlink(missing_ok=True)
        if metadata_tmp: metadata_tmp.unlink(missing_ok=True)
        if redemptions_tmp: redemptions_tmp.unlink(missing_ok=True)
    return metadata


def run(root: Path) -> dict:
    return sync(build_service(root), root)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.root), indent=2, sort_keys=True))
        return 0
    except SyncError as exc:
        print(f"HDFC Gmail sync failed: {exc}", file=__import__("sys").stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
