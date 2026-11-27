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



def answer_question(q: str, df: pd.DataFrame, use_llm: bool = False) -> str:
    ql = q.lower().strip()
    audit("QA_QUERY", q[:80])

    # 1. "how much on X in Y?"
    m = re.search(r"how much (?:on|for) (\w+) in (\w+)", ql)
    if m:
        cat, month = m.group(1), _month_num(m.group(2))
        if month:
            sub = df[(df["category"].str.lower() == cat) &
                     (df["date"].dt.month == month)]
            if sub.empty:
                return f"No {cat} transactions found in {MONTHS[month-1].title()}."
            return (f"You spent {_fmt(sub['amount'].sum())} on {cat} "
                    f"in {MONTHS[month-1].title()} across {len(sub)} transactions.")

    
    # 2. "how much on X?"
    m = re.search(r"how much (?:on|for) (\w+)\s*\??$", ql)
    if m:
        cat = m.group(1)
        sub = df[df["category"].str.lower() == cat]
        if sub.empty:
            return f"I found no transactions in category '{cat}'."
        return f"You spent {_fmt(sub['amount'].sum())} on {cat} in total."


    # 3. biggest / most
    if any(w in ql for w in ("biggest", "most", "top", "highest")):
        sc = spend_by_category(df)
        if sc.empty:
            return "No spend data available."
        row = sc.iloc[0]
        return f"Your biggest spending category is {row['category']} " \
               f"({_fmt(row['amount'])}, {row['pct']}% of total)."

    