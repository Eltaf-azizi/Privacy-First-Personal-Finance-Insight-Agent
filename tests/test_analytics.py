import pandas as pd
from src.analytics import monthly_summary, spend_by_category


def test_monthly_summary():
    df = pd.DataFrame({
        "date": pd.to_datetime(["2026-01-05", "2026-01-20", "2026-02-10"]),
        "amount": [-10.0, -20.0, -30.0],
        "category": ["Groceries"]*3,
        "merchant": ["A"]*3,
    })
    ms = monthly_summary(df)
    assert len(ms) == 2
    assert ms.iloc[0]["spent"] == 30.0
    assert ms.iloc[1]["spent"] == 30.0


def test_spend_by_category():
    df = pd.DataFrame({
        "date": pd.to_datetime(["2026-01-05", "2026-01-06"]),
        "amount": [-10.0, -5.0],
        "category": ["Groceries", "Dining"],
        "merchant": ["A","B"],
    })
    sc = spend_by_category(df)
    assert set(sc["category"]) == {"Groceries", "Dining"}