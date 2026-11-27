"""
Natural-language Q&A over the transaction data.
Deterministic parser handles all common intents.
Local LLM used only for fallback phrasing (optional, localhost-only).
"""
from __future__ import annotations

import re
import pandas as pd

from .analytics import monthly_summary, spend_by_category
from .config import get
from .logger import get_logger
from .privacy import assert_local, audit

_log = get_logger(__name__)

MONTHS = ["january", "february", "march", "april", "may", "june", "july",
          "august", "september", "october", "november", "december"]


def _fmt(x) -> str:
    return f"£{abs(float(x)):,.2f}"


def _month_num(name: str) -> int | None:
    name = name.lower()
    return MONTHS.index(name) + 1 if name in MONTHS else None
