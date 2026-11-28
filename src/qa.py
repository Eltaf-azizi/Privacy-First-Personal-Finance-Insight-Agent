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


    # 4. total spend
    if "total" in ql:
        total = abs(df[df["amount"] < 0]["amount"].sum())
        return f"Your total spending is {_fmt(total)} across {len(df)} transactions."


    # 5. anomalies
    if any(w in ql for w in ("anomal", "unusual", "flag", "suspicious")):
        if "is_anomaly" not in df.columns:
            from .anomaly import flag_anomalies
            df = flag_anomalies(df)
        n = int(df["is_anomaly"].sum())
        if n == 0:
            return "No unusual transactions detected."
        return f"I flagged {n} unusual transactions. " \
               f"Ask 'show anomalies' for details."

    
    # 6. comparison "compare X and Y"
    m = re.search(r"compare (\w+) and (\w+)", ql)
    if m:
        a, b = m.group(1), m.group(2)
        sa = df[df["category"].str.lower() == a]["amount"].sum()
        sb = df[df["category"].str.lower() == b]["amount"].sum()
        return f"{a.title()}: {_fmt(sa)} | {b.title()}: {_fmt(sb)}. " \
               f"You spent more on {a.title() if abs(sa) > abs(sb) else b.title()}."


    # 7. "how many transactions in <month>"
    m = re.search(r"how many transactions in (\w+)", ql)
    if m:
        month = _month_num(m.group(1))
        if month:
            n = int((df["date"].dt.month == month).sum())
            return f"There are {n} transactions in {MONTHS[month-1].title()}."

    
    # 8. "last month" summary
    if "last month" in ql:
        ms = monthly_summary(df)
        if ms.empty:
            return "No data available."
        row = ms.iloc[-1]
        return (f"Last month ({row['month'].strftime('%B %Y')}) you spent "
                f"{_fmt(row['spent'])} and earned {_fmt(row['earned'])}.")


    # Fallback — local LLM phrases an answer from aggregates only
    if use_llm:
        summary = spend_by_category(df).to_string(index=False)
        url = get("categorise", "llm_endpoint")
        assert_local(url)
        import requests
        try:
            r = requests.post(url, timeout=30, json={
                "model": get("categorise", "llm_model", "llama3.2"),
                "prompt": f"Spending summary:\n{summary}\nQuestion: {q}\nAnswer:",
                "stream": False,
            })
            return r.json().get("response", "").strip()
        except Exception as e:
            _log.warning("LLM Q&A fallback failed: %s", e)

    return ("I couldn't parse that. Try asking:\n"
            "• how much on dining in march?\n"
            "• what is my biggest category?\n"
            "• what is my total spend?\n"
            "• how many transactions in january?\n"
            "• compare groceries and dining\n"
            "• are there any unusual transactions?")
