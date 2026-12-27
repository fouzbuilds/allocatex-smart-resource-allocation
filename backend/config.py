"""AllocateX configuration. DB path overridable via ALLOCATEX_DB env var."""

import os
from pathlib import Path

APP_NAME = "AllocateX"
BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BACKEND_DIR.parent
FRONTEND_DIR = PROJECT_ROOT / "frontend"

# Inventory below these levels is flagged as "low" on the dashboard.
LOW_STOCK_THRESHOLDS = {"food": 100, "water": 100, "medicine": 30, "tents": 20}


def get_db_path():
    return os.environ.get("ALLOCATEX_DB", str(BACKEND_DIR / "allocatex.db"))
