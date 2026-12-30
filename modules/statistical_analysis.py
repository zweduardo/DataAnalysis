import itertools

import numpy as np
import pandas as pd
from scipy import stats

from config import SIGNIFICANCE_LEVEL
from utils.stat_helpers import correlation, detect_normality


def descriptive_statistics(df):
    numeric = df.select_dtypes(include=np.number)
    if numeric.empty:
        return pd.DataFrame()
    return (
        numeric.describe(percentiles=[0.25, 0.5, 0.75])
        .T.rename(columns={"50%": "median", "25%": "q1", "75%": "q3"})
        .assign(skew=numeric.skew())
    )


def correlation_analysis(df, target=None, method="auto"):
    numeric = df.select_dtypes(include=np.number)
    pairs = []
    for a, b in itertools.combinations(numeric.columns, 2):
        chosen, r, p = (
            correlation(numeric[a], numeric[b])
            if method == "auto"
            else _correlation_with_method(numeric[a], numeric[b], method)
        )
        if np.isfinite(r):
            pairs.append(
                {"a": a, "b": b, "method": chosen, "r": r, "p_value": p, "strength": abs(r)}
            )
    pairs = (
        pd.DataFrame(pairs).sort_values("strength", ascending=False)
        if pairs
        else pd.DataFrame(columns=["a", "b", "method", "r", "p_value", "strength"])
    )
    matrix = numeric.corr(method="spearman" if method == "auto" else method)
    if target in numeric.columns:
        pairs = pairs[(pairs.a == target) | (pairs.b == target)]
    return matrix, pairs


def _correlation_with_method(a, b, method):
    pair = pd.concat([a, b], axis=1).dropna()
    if len(pair) < 3:
        return method, np.nan, np.nan
    result = {
        "pearson": stats.pearsonr,
        "spearman": stats.spearmanr,
        "kendall": stats.kendalltau,
    }[method](pair.iloc[:, 0], pair.iloc[:, 1])
    return method, float(result.statistic), float(result.pvalue)


def group_comparisons(df):
    results = []
    nums = df.select_dtypes(include=np.number).columns
    cats = [c for c in df.columns if c not in nums and 2 <= df[c].nunique() <= 5]
    for cat in cats[:8]:
        for num in nums[:20]:
            groups = [
                g[num].dropna()
                for _, g in df.groupby(cat, observed=True)
                if len(g[num].dropna()) >= 2
            ]
            if len(groups) < 2:
                continue
            normal = all(detect_normality(g)[0] for g in groups)
            try:
                if len(groups) == 2:
                    test = "t-test" if normal else "Mann-Whitney"
                    stat, p = (
                        stats.ttest_ind(*groups, equal_var=False)
                        if normal
                        else stats.mannwhitneyu(*groups)
                    )
                else:
                    test = "ANOVA" if normal else "Kruskal-Wallis"
                    stat, p = stats.f_oneway(*groups) if normal else stats.kruskal(*groups)
                if p < SIGNIFICANCE_LEVEL:
                    results.append(
                        {
                            "category": cat,
                            "numeric": num,
                            "test": test,
                            "statistic": float(stat),
                            "p_value": float(p),
                        }
                    )
            except ValueError:
                pass
    return (
        pd.DataFrame(results).sort_values("p_value")
        if results
        else pd.DataFrame(columns=["category", "numeric", "test", "statistic", "p_value"])
    )


def categorical_associations(df):
    cats = [c for c in df.select_dtypes(exclude=np.number) if 2 <= df[c].nunique() <= 10]
    rows = []
    for a, b in itertools.combinations(cats[:12], 2):
        table = pd.crosstab(df[a], df[b])
        try:
            chi, p, _, _ = stats.chi2_contingency(table)
            if p < SIGNIFICANCE_LEVEL:
                rows.append({"a": a, "b": b, "chi2": chi, "p_value": p})
        except ValueError:
            pass
    return (
        pd.DataFrame(rows).sort_values("p_value")
        if rows
        else pd.DataFrame(columns=["a", "b", "chi2", "p_value"])
    )
