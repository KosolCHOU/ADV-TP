"""Exercise 4: Factory pattern for data transformations."""

import numpy as np
import pandas as pd
import pytest

from data_cleaning import (
    DataTransform,
    NormalizeColumns,
    RemoveDuplicates,
    StandardizeText,
    TransformFactory,
)


def test_transform_interface_is_abstract():
    with pytest.raises(TypeError):
        DataTransform()


def test_normalize_scales_columns_to_zero_one():
    df = pd.DataFrame({"age": [20, 30, 40], "name": ["A", "B", "C"]})

    result = NormalizeColumns().apply(df)

    assert result["age"].tolist() == [0.0, 0.5, 1.0]
    assert result["name"].tolist() == ["A", "B", "C"]


def test_normalize_only_the_chosen_columns_and_keeps_nan():
    df = pd.DataFrame({"id": [1, 2, 3], "score": [50, np.nan, 100]})

    result = NormalizeColumns(columns=["score"]).apply(df)

    assert result["id"].tolist() == [1, 2, 3]
    assert result.loc[0, "score"] == 0.0
    assert np.isnan(result.loc[1, "score"])
    assert result.loc[2, "score"] == 1.0


def test_normalize_a_constant_column_gives_zero():
    df = pd.DataFrame({"x": [5, 5, 5]})

    assert NormalizeColumns().apply(df)["x"].tolist() == [0.0, 0.0, 0.0]


def test_normalize_rejects_unknown_columns():
    with pytest.raises(ValueError, match="height"):
        NormalizeColumns(columns=["height"]).apply(pd.DataFrame({"x": [1]}))


def test_remove_duplicates_drops_repeated_rows():
    df = pd.DataFrame({"name": ["A", "A", "B"], "age": [1, 1, 2]})

    result = RemoveDuplicates().apply(df)

    assert result["name"].tolist() == ["A", "B"]
    assert result.index.tolist() == [0, 1]


def test_remove_duplicates_can_use_a_subset_of_columns():
    df = pd.DataFrame({"name": ["A", "A", "B"], "age": [1, 9, 2]})

    result = RemoveDuplicates(subset=["name"]).apply(df)

    assert result["age"].tolist() == [1, 2]


def test_standardize_text_trims_and_lowercases():
    df = pd.DataFrame(
        {"city": ["  New   YORK ", "chicago", None], "score": [1, 2, 3]}
    )

    result = StandardizeText().apply(df)

    assert result.loc[0, "city"] == "new york"
    assert result.loc[1, "city"] == "chicago"
    assert pd.isna(result.loc[2, "city"])
    assert result["score"].tolist() == [1, 2, 3]


def test_standardize_text_title_case():
    df = pd.DataFrame({"city": ["los angeles"]})

    result = StandardizeText(case="title").apply(df)

    assert result.loc[0, "city"] == "Los Angeles"


def test_standardize_text_rejects_an_unknown_case():
    with pytest.raises(ValueError):
        StandardizeText(case="camel")


def test_transforms_do_not_change_the_input(sample_df):
    before = sample_df.copy()

    for transform in (
        NormalizeColumns(),
        RemoveDuplicates(),
        StandardizeText(),
    ):
        transform.apply(sample_df)

    pd.testing.assert_frame_equal(sample_df, before)


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("normalize", NormalizeColumns),
        ("remove_duplicates", RemoveDuplicates),
        ("standardize_text", StandardizeText),
        ("  Standardize_Text ", StandardizeText),
    ],
)
def test_factory_creates_a_transform_from_its_name(name, expected):
    assert isinstance(TransformFactory.create(name), expected)


def test_factory_passes_options_to_the_transform():
    transform = TransformFactory.create("normalize", columns=["age"])

    assert transform.columns == ["age"]


def test_factory_rejects_an_unknown_name():
    with pytest.raises(ValueError, match="remove_duplicates"):
        TransformFactory.create("fill_mean")


def test_factory_can_register_a_new_transform(monkeypatch):
    monkeypatch.setattr(
        TransformFactory, "_registry", dict(TransformFactory._registry)
    )

    class DropColumnId(DataTransform):
        def apply(self, df):
            return df.drop(columns="id")

    TransformFactory.register("drop_id", DropColumnId)

    assert "drop_id" in TransformFactory.available()
    assert isinstance(TransformFactory.create("drop_id"), DropColumnId)


def test_factory_only_registers_data_transforms():
    with pytest.raises(TypeError):
        TransformFactory.register("bad", dict)
