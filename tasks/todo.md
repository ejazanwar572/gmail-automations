# Plan: All Cards Portfolio Matrix Page (`$ui-ux-pro-max`)

## Status: Completed ✅

## Tasks
- [x] Create `portfolio_catalog.json` at repo root holding structured metadata for PhonePe SBI SELECT BLACK (`••3366`), Airtel Axis (`••6969`), Federal Scapia (`••6411`), and IDFC FIRST Millennia (`••4099`) (removed promotional false-positives IndusInd Legend & YES Bank).
- [x] Build `portfolio_sync.py` at repo root:
  - [x] Live Gmail alert syncing into `portfolio_alerts_cache.json` (synced 300 SBI, 102 Axis, 49 Scapia alerts).
  - [x] `compute_portfolio_matrix()` combining DCBM, HSBC Live+, ICICI Sapphiro Dual, and all 4 inbox-synced cards.
- [x] Build `portfolio_overview_app.py` with `$ui-ux-pro-max` Dark OLED Luxury tokens (`#020617` / `#0e1425`, `tabular-nums`, sticky `Card` column, horizontal-scroll wrapper, KPI strip, interactive filters, and Recent Inbox Alerts table).
- [x] Wire `"All Cards · Portfolio Matrix"` into `card_options` and router gates in `hdfc_dcbm_app.py`, `hsbc_live_plus_app.py`, and `icici_sapphiro_app.py`.
- [x] Add `run_portfolio_sync()` to `sync_all_cards.py` for hourly daemon updates.
- [x] Verify with `py_compile` and Streamlit `AppTest` across `portfolio_overview_app.py` and `hdfc_dcbm_app.py`.
