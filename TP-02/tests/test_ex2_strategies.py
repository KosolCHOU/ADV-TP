"""Exercise 2: Strategy pattern for missing values."""

import numpy as np
import pandas as pd
import pytest

from data_cleaning import (
    DataCleaner,
    DropMissing,
    FillMean,
    FillMode,
    MissingValueStrategy,
)


def test_strategy_interface_is_abstract():
    with pytest.raises(TypeError):
        MissingValueStrategy()


def test_drop_missing_keeps_only_complete_rows(sample_df):
    result = DropMissing().handle(sample_df)

    assert result["name"].tolist() == ["Alice", "Eva"]


def test_fill_mean_uses_each_numeric_column_mean(sample_df):
    result = FillMean().handle(sample_df)

    assert result.isna().sum().sum() == 0
    assert result.loc[1, "age"] == pytest.approx(30.25)
    assert result.loc[3, "height_cm"] == pytest.approx(167.0)
    assert result.loc[1, "weight_kg"] == pytest.approx(70.0)
    assert result.loc[2, "score"] == pytest.approx(86.0)


def test_fill_mode_uses_the_most_frequent_value():
    df = pd.DataFrame(
        {
            "city": ["Phnom Penh", "Phnom Penh", "Siem Reap", None],
            "rooms": [2, 2, 3, np.nan],
        }
    )

    result = FillMode().handle(df)

    assert result.loc[3, "city"] == "Phnom Penh"
    assert result.loc[3, "rooms"] == 2


def test_strategies_do_not_change_the_input(sample_df):
    before = sample_df.copy()

    for strategy in (DropMissing(), FillMean(), FillMode()):
        strategy.handle(sample_df)

    pd.testing.assert_frame_equal(sample_df, before)


def test_cleaner_applies_the_chosen_strategy(sample_df):
    cleaner = DataCleaner(DropMissing())

    assert len(cleaner.clean(sample_df)) == 2


def test_cleaner_strategy_can_be_switched(sample_df):
    cleaner = DataCleaner(DropMissing())
    cleaner.strategy = FillMean()

    assert isinstance(cleaner.strategy, FillMean)
    assert len(cleaner.clean(sample_df)) == 7


def test_cleaner_rejects_objects_that_are_not_strategies():
    with pytest.raises(TypeError):
        DataCleaner("drop")
    cleaner = DataCleaner(DropMissing())
    with pytest.raises(TypeError):
        cleaner.strategy = "mean"
