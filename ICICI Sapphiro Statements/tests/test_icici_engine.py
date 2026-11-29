from datetime import date
import json
from pathlib import Path
import sys

CARD_DIR = Path(__file__).resolve().parents[1]
if str(CARD_DIR) not in sys.path:
    sys.path.insert(0, str(CARD_DIR))

import icici_engine


def test_reconcile_transactions_detects_discount_refund_and_unbilled():
    statements_data = {
        "statements": [{"period_end": "2026-11-15", "credit_limit": 300000.0}],
        "transactions": [
            {
                "date": "2026-10-12",
                "serial_no": "1",
                "card_ending": "9006",
                "card_label": "AMEX ••9006",
                "merchant": "RELIANCE DIGITAL",
                "amount": 22707.50,
                "is_credit": False,
                "is_payment": False,
            },
            {
                "date": "2026-05-09",
                "serial_no": "2",
                "card_ending": "9009",
                "card_label": "MC ••9009",
                "merchant": "FLIPKART INTERNET",
                "amount": 10628.00,
                "is_credit": True,
                "is_payment": False,
            },
            {
                "date": "2026-05-02",
                "serial_no": "3",
                "card_ending": "9006",
                "card_label": "AMEX ••9006",
                "merchant": "BBPS Payment received",
                "amount": 10727.00,
                "is_credit": True,
                "is_payment": True,
            },
        ],
    }
    alerts = [
        {
            "message_id": "m1",
            "date": "2026-10-12",
            "card_ending": "9006",
            "card_label": "AMEX ••9006",
            "merchant": "RELIANCE DIGITAL",
            "amount": 27249.00,
        },
        {
            "message_id": "m2",
            "date": "2026-11-29",
            "card_ending": "9009",
            "card_label": "MC ••9009",
            "merchant": "AMAZON PAY INDIA",
            "amount": 16241.23,
        },
    ]

    reconciled = icici_engine.reconcile_transactions(statements_data, alerts)
    by_status = {r["status"]: r for r in reconciled}

    assert "DISCOUNTED" in by_status
    assert by_status["DISCOUNTED"]["discount_saved"] == 4541.50
    assert "REFUNDED" in by_status
    assert by_status["REFUNDED"]["refund_amount"] == 10628.00
    assert "UNBILLED" in by_status
    assert by_status["UNBILLED"]["net_amount"] == 16241.23


def test_compute_dashboard_data_with_live_cache():
    data = icici_engine.compute_all_dashboard_data(CARD_DIR, ref_date=date(2026, 11, 30))
    assert data["fy_label"] == "FY 2026-27"
    assert data["portfolio"]["credit_limit"] == 300000.0
    assert data["portfolio"]["discounts_fy"] > 5000.0
    assert data["gates"]["bms"]["met"] is True
    assert data["gates"]["lounge"]["target"] == 75000.0
