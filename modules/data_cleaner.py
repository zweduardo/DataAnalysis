import numpy as np
import pandas as pd

from config import MISSING_THRESHOLD, OUTLIER_IQR_MULTIPLIER
from utils.stat_helpers import detect_normality, outlier_mask


def clean_data(df, options=None):
    """Apply conservative defaults without mutating source data."""
    options = options or {}
    result = df.copy(deep=True)
    actions = []
    for col in list(result.columns):
        missing = result[col].isna().mean()
        unique = result[col].nunique(dropna=False)
        is_text = not pd.api.types.is_numeric_dtype(result[col])
        is_id = (
            is_text
            and result[col].notna().sum()
            and result[col].nunique() / result[col].notna().sum() > 0.9
        )
        if result[col].isna().all() or unique <= 1 or missing > MISSING_THRESHOLD or is_id:
            reason = (
                "all missing"
                if result[col].isna().all()
                else "constant"
                if unique <= 1
                else "more than 50% missing"
                if missing > MISSING_THRESHOLD
                else "probable identifier"
            )
            actions.append({"action": "Removed column", "column": col, "reason": reason})
            result.drop(columns=col, inplace=True)
    before = len(result)
    result.drop_duplicates(inplace=True)
    if before - len(result):
        actions.append(
            {
                "action": "Removed duplicates",
                "column": "—",
                "reason": f"{before - len(result)} exact rows",
            }
        )
    for col in result.columns:
        if not result[col].isna().any():
            continue
        if pd.api.types.is_numeric_dtype(result[col]):
            normal, _ = detect_normality(result[col])
            method = "mean" if normal else "median"
            value = result[col].mean() if normal else result[col].median()
        else:
            method = "mode"
            modes = result[col].mode(dropna=True)
            value = modes.iloc[0] if not modes.empty else "Unknown"
        n = int(result[col].isna().sum())
        result[col] = result[col].fillna(value)
        actions.append(
            {"action": "Imputed missing", "column": col, "reason": f"{n} values using {method}"}
        )
    flags = {}
    for col in result.select_dtypes(include=np.number):
        flags[col] = outlier_mask(result[col], OUTLIER_IQR_MULTIPLIER)
    return result, pd.DataFrame(actions), flags
