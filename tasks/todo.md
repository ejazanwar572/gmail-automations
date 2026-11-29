# Implementation Plan: ICICI Sapphiro Dual Dashboard (Design 2 — Obsidian Executive)

- [x] Build `ICICI Sapphiro Statements/icici_engine.py` (Gmail alert sync, PDF statement parser, alert-to-statement discount/refund reconciler, FY & quarterly gate metrics)
- [x] Create `ICICI Sapphiro Statements/run_workflow.py` and populate initial `gmail_alerts.json`, `statements_data.json`, and `dashboard_summary.json`
- [x] Build `ICICI Sapphiro Statements/icici_sapphiro_app.py` using the Obsidian & Champagne Gold Design 2 methodology (matching `hdfc_dcbm_app.py`)
- [x] Wire ICICI Sapphiro Dual into `hdfc_dcbm_app.py` card switcher & router, and add to `sync_all_cards.py`
- [x] Add unit tests in `ICICI Sapphiro Statements/tests/test_icici_engine.py` and verify `pytest` + Streamlit app load cleanly
