import pandas as pd
from src.categorise import apply_rules, categorise


def _df():
    return pd.DataFrame({
        "date": pd.to_datetime(["2026-01-01"]*3),
        "description": ["TESCO", "UBER", "UNKNOWN SHOP"],
        "merchant": ["TESCO", "UBER", "UNKNOWN SHOP"],
        "amount": [-10.0, -5.0, -8.0],
    })


def test_rules():
    out = apply_rules(_df())
    assert out.loc[0, "category"] == "Groceries"
    assert out.loc[1, "category"] == "Transport"
    assert pd.isna(out.loc[2, "category"])


def test_full_categorise_no_llm():
    out = categorise(_df(), use_llm=False, use_ml=False)
    assert out["category"].notna().all()
    assert out.loc[2, "category"] == "Other"