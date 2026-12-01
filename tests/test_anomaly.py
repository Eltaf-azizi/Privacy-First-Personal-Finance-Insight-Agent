import pandas as pd
from src.anomaly import flag_anomalies


def test_detects_outlier():
    amounts = [-10.0]*20 + [-500.0]
    df = pd.DataFrame({
        "date": pd.date_range("2026-01-01", periods=21),
        "amount": amounts,
        "category": ["Shopping"]*21,
        "merchant": ["X"]*21,
    })
    out = flag_anomalies(df)
    assert out.iloc[-1]["is_anomaly"]
    assert not out.iloc[0]["is_anomaly"]