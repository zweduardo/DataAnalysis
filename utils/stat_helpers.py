import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.outliers_influence import variance_inflation_factor


def clean_numeric(series):
    return pd.to_numeric(series, errors="coerce").dropna()


def detect_normality(series):
    values = clean_numeric(series)
    if len(values) < 3:
        return False, np.nan
    sample = (
        values.sample(min(len(values), 5000), random_state=42) if len(values) > 5000 else values
    )
    try:
        p = float(stats.shapiro(sample).pvalue)
        return p > 0.05, p
    except ValueError:
        return False, np.nan


def choose_correlation_method(a, b):
    return "pearson" if detect_normality(a)[0] and detect_normality(b)[0] else "spearman"


def correlation(a, b):
    pair = pd.concat([a, b], axis=1).dropna()
    if len(pair) < 3:
        return "pearson", np.nan, np.nan
    method = choose_correlation_method(pair.iloc[:, 0], pair.iloc[:, 1])
    result = (
        stats.pearsonr(pair.iloc[:, 0], pair.iloc[:, 1])
        if method == "pearson"
        else stats.spearmanr(pair.iloc[:, 0], pair.iloc[:, 1])
    )
    return method, float(result.statistic), float(result.pvalue)


def outlier_mask(series, multiplier=1.5):
    q1, q3 = series.quantile([0.25, 0.75])
    iqr = q3 - q1
    return (series < q1 - multiplier * iqr) | (series > q3 + multiplier * iqr)


def calculate_vif(df):
    numeric = df.select_dtypes(include=np.number).dropna()
    if numeric.shape[1] < 2 or numeric.shape[0] < 3:
        return pd.DataFrame(columns=["feature", "vif"])
    numeric = numeric.loc[:, numeric.nunique() > 1]
    try:
        return pd.DataFrame(
            {
                "feature": numeric.columns,
                "vif": [
                    variance_inflation_factor(numeric.values, i) for i in range(numeric.shape[1])
                ],
            }
        )
    except (ValueError, np.linalg.LinAlgError):
        return pd.DataFrame(columns=["feature", "vif"])


def effect_size(a, b):
    a, b = clean_numeric(a), clean_numeric(b)
    if len(a) < 2 or len(b) < 2:
        return np.nan
    pooled = np.sqrt(((len(a) - 1) * a.var() + (len(b) - 1) * b.var()) / (len(a) + len(b) - 2))
    return (a.mean() - b.mean()) / pooled if pooled else np.nan
