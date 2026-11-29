#!/usr/bin/env python3
"""Automated sync workflow entrypoint for ICICI Sapphiro Dual Credit Cards."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

CARD_DIR = Path(__file__).resolve().parent
if str(CARD_DIR) not in sys.path:
    sys.path.insert(0, str(CARD_DIR))

import icici_engine


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync ICICI Sapphiro Dual alerts & statements.")
    parser.add_argument("--in-process", action="store_true", help="Run pipeline in-process (daemon mode).")
    parser.parse_args()

    meta = icici_engine.trigger_live_sync(CARD_DIR)
    print(f"ICICI Sapphiro sync complete: {meta.get('alert_count', 0)} alerts synced.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
