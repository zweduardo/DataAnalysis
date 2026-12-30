import pandas as pd

from config import OUTLIER_IQR_MULTIPLIER
from utils.stat_helpers import detect_normality, outlier_mask

from .data_loader import classify_columns


def profile_data(df):
    numeric, categorical, dates = classify_columns(df)
    rows = []
    alerts = []
    for col in df.columns:
        s = df[col]
        missing = float(s.isna().mean())
        unique = int(s.nunique(dropna=True))
        item = {
            "column": col,
            "dtype": str(s.dtype),
            "missing_pct": round(missing * 100, 1),
            "unique": unique,
            "outliers": None,
            "normality_p": None,
            "top_values": "",
        }
        if col in numeric:
            vals = s.dropna()
            item["outliers"] = (
                int(outlier_mask(vals, OUTLIER_IQR_MULTIPLIER).sum()) if len(vals) else 0
            )
            _, item["normality_p"] = detect_normality(vals)
        else:
            item["top_values"] = " · ".join(
                f"{k} ({v})" for k, v in s.value_counts(dropna=True).head(5).items()
            )
        rows.append(item)
        if missing > 0.5:
            alerts.append(
                {"level": "warning", "text": f"'{col}' has {missing:.0%} missing values."}
            )
        non_null = int(s.notna().sum())
        if s.dtype == "object" and non_null and unique / non_null > 0.9:
            alerts.append(
                {"level": "info", "text": f"'{col}' is nearly unique and may be an identifier."}
            )
    return {
        "shape": df.shape,
        "numeric": numeric,
        "categorical": categorical,
        "datetime": dates,
        "missing_pct": float(df.isna().mean().mean() * 100),
        "duplicates": int(df.duplicated().sum()),
        "columns": pd.DataFrame(rows),
        "alerts": alerts,
    }
