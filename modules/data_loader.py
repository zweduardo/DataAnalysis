import csv
import io

import chardet
import pandas as pd


def inspect_upload(uploaded):
    """Return sheet names for Excel or a singleton list for CSV."""
    if uploaded.name.lower().endswith((".xlsx", ".xls")):
        return pd.ExcelFile(uploaded).sheet_names
    return [None]


def load_file(uploaded, sheet_name=None):
    raw = uploaded.getvalue()
    if uploaded.name.lower().endswith((".xlsx", ".xls")):
        return pd.read_excel(io.BytesIO(raw), sheet_name=sheet_name)
    encoding = chardet.detect(raw[:100_000]).get("encoding") or "utf-8"
    text = raw.decode(encoding, errors="replace")
    try:
        sep = csv.Sniffer().sniff(text[:10_000], delimiters=",;\t").delimiter
    except csv.Error:
        sep = ","
    return pd.read_csv(io.StringIO(text), sep=sep)


def classify_columns(df):
    dates = []
    for col in df.select_dtypes(include="object"):
        parsed = pd.to_datetime(df[col], errors="coerce")
        if df[col].notna().sum() and parsed.notna().mean() > 0.8:
            dates.append(col)
    numeric = df.select_dtypes(include="number").columns.tolist()
    categorical = [c for c in df.columns if c not in numeric and c not in dates]
    return numeric, categorical, dates
