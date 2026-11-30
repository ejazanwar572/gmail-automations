from datetime import date
from pathlib import Path
import sys

CARD_DIR = Path(__file__).resolve().parents[1]
if str(CARD_DIR) not in sys.path:
    sys.path.insert(0, str(CARD_DIR))

import icici_engine


def test_reconcile_excludes_emi_and_flags_refund():
    statements_data = {
        "statements": [{"period_end": "2026-11-15", "credit_limit": 300000.0}],
        "transactions": [
            {
                "date": "2026-10-12",
                "serial_no": "1",
                "card_ending": "9006",
                "card_label": "AMEX ••9006",
                "merchant": "RELIANCE DIGITAL",
                "amount": 27249.00,
                "is_credit": False,
                "is_payment": False,
                "is_emi": False,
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
                "is_emi": False,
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
            "is_emi": False,
        },
        {
            "message_id": "m2",
            "date": "2026-11-29",
            "card_ending": "9009",
            "card_label": "MC ••9009",
            "merchant": "AMAZON PAY INDIA PRIVA",
            "amount": 16241.23,
            "is_emi": True,
            "emi_note": "3m No-Cost EMI",
        },
    ]

    reconciled = icici_engine.reconcile_transactions(statements_data, alerts)
    by_status = {r["status"]: r for r in reconciled}

    assert "SETTLED" in by_status
    assert by_status["SETTLED"]["eligible"] is True
    assert "REFUNDED" in by_status
    assert by_status["REFUNDED"]["refund_amount"] == 10628.00
    assert "EMI (EXCLUDED)" in by_status
    assert by_status["EMI (EXCLUDED)"]["eligible"] is False
    assert by_status["EMI (EXCLUDED)"]["is_emi"] is True


def test_compute_milestone_ladder_tiers():
    assert icici_engine.compute_milestone_ladder(399999.0)["unlocked_rp"] == 0

    tier_4l = icici_engine.compute_milestone_ladder(400000.0)
    assert tier_4l["unlocked_rp"] == 4000
    assert tier_4l["unlocked_value_inr"] == 1000.0
    assert tier_4l["next_target"] == 500000

    tier_5l = icici_engine.compute_milestone_ladder(550000.0)
    assert tier_5l["unlocked_rp"] == 6000
    assert tier_5l["unlocked_value_inr"] == 1500.0

    tier_cap = icici_engine.compute_milestone_ladder(1500000.0)
    assert tier_cap["unlocked_rp"] == 20000
    assert tier_cap["unlocked_value_inr"] == 5000.0


def test_compute_dashboard_data_anniversary_and_emi_exclusion():
    data = icici_engine.compute_all_dashboard_data(CARD_DIR, ref_date=date(2026, 11, 30))
    assert data["fy_label"] == "FY 2026-27"
    assert data["anniversary_label"] == "Aug 2026 – Jul 2027"
    assert data["portfolio"]["discounts_fy"] == 0.0
    assert data["portfolio"]["emi_fy"] == 16241.23
    # Eligible Q3 & Anniv Yr 2 = 33,760 (Oct) + 12,400 (Nov 27) = 46,160.00 (excludes Nov 29 EMI & May Goibibo)
    assert data["gates"]["lounge"]["spend"] == 46160.00
    assert data["gates"]["milestone"]["eligible_spend"] == 46160.00
    assert data["gates"]["bms"]["met"] is True
