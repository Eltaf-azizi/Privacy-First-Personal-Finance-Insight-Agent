from io import StringIO
import pandas as pd
from src.ingest import load_transactions, auto_detect_mapping


def test_load_basic():
    csv = StringIO("Date,Description,Amount\n2026-01-01,TESCO,-20\n")
    df = load_transactions(csv, mapping={"Date":"date",
                                         "Description":"description",
                                         "Amount":"amount"})
    assert len(df) == 1
    assert df.iloc[0]["merchant"] == "TESCO"


def test_auto_detect():
    df_raw = pd.DataFrame({"Date": ["2026-01-01"], "Text": ["TESCO"], "Sum": ["-20"]})
    m = auto_detect_mapping(df_raw)
    assert m == {"Date": "date", "Sum": "amount", "Text": "description"}


def test_drop_invalid_rows():
    csv = StringIO("Date,Description,Amount\nbad,x,10\n2026-01-01,y,-5\n")
    df = load_transactions(csv, mapping={"Date":"date","Description":"description","Amount":"amount"})
    assert len(df) == 1