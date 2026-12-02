import pandas as pd
from src.qa import answer_question


def _df():
    return pd.DataFrame({
        "date": pd.to_datetime(["2026-03-01", "2026-03-15", "2026-01-10"]),
        "amount": [-30.0, -20.0, -5.0],
        "category": ["Dining", "Dining", "Transport"],
        "merchant": ["A","B","C"],
    })


def test_category_in_month():
    a = answer_question("how much on dining in march?", _df())
    assert "£50.00" in a


def test_biggest_category():
    a = answer_question("what is my biggest category?", _df())
    assert "Dining" in a


def test_total():
    a = answer_question("what is my total spend?", _df())
    assert "£55.00" in a