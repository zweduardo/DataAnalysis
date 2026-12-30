import numpy as np
import pandas as pd

from modules.data_cleaner import clean_data
from modules.profiler import profile_data
from modules.statistical_analysis import correlation_analysis


def test_cleaner_preserves_original_and_removes_unusable_columns():
    source = pd.DataFrame(
        {
            "x": [1, np.nan, 1, 1],
            "constant": [1] * 4,
            "empty": [np.nan] * 4,
            "name": ["a", "b", "c", "d"],
        }
    )
    cleaned, actions, _ = clean_data(source)
    assert source["x"].isna().sum() == 1
    assert "constant" not in cleaned and "empty" not in cleaned
    assert cleaned["x"].isna().sum() == 0


def test_profile_and_correlations():
    df = pd.DataFrame({"a": range(20), "b": [x * 2 for x in range(20)], "group": ["a", "b"] * 10})
    profile = profile_data(df)
    _, pairs = correlation_analysis(df)
    assert len(profile["numeric"]) == 2
    assert abs(pairs.iloc[0].r) > 0.99
