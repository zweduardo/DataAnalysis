import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler, RobustScaler, StandardScaler

from config import MAX_CATEGORICAL_UNIQUE, REDUNDANCY_CORRELATION
from utils.stat_helpers import calculate_vif, detect_normality, outlier_mask


def feature_recommendations(df):
    rows = []
    for col in df.select_dtypes(include=np.number):
        s = df[col]
        normal, _ = detect_normality(s)
        outliers = outlier_mask(s).mean()
        method = (
            "standard"
            if normal
            else "robust"
            if outliers > 0.05
            else "log"
            if s.skew() > 1 and (s >= 0).all()
            else "minmax"
        )
        rows.append({"column": col, "method": method})
    corr = df.select_dtypes(include=np.number).corr()
    redundant = [
        {"a": a, "b": b, "r": corr.loc[a, b]}
        for i, a in enumerate(corr.columns)
        for b in corr.columns[i + 1 :]
        if abs(corr.loc[a, b]) >= REDUNDANCY_CORRELATION
    ]
    return pd.DataFrame(rows), pd.DataFrame(redundant), calculate_vif(df)


def transform_features(df, scale=False, encode=False):
    result = df.copy()
    log = []
    if scale:
        recs, _, _ = feature_recommendations(result)
        for _, row in recs.iterrows():
            col, method = row.column, row.method
            s = result[[col]]
            if method == "log":
                result[col] = np.log1p(result[col].clip(lower=0))
            else:
                scaler = {
                    "standard": StandardScaler(),
                    "robust": RobustScaler(),
                    "minmax": MinMaxScaler(),
                }[method]
                result[col] = scaler.fit_transform(s)
            log.append(f"Scaled {col} ({method})")
    if encode:
        cols = [
            c
            for c in result.select_dtypes(exclude=np.number)
            if result[c].nunique() <= MAX_CATEGORICAL_UNIQUE
        ]
        if cols:
            result = pd.get_dummies(result, columns=cols, dtype=int)
            log.append(f"One-hot encoded {len(cols)} categorical columns")
    return result, log
