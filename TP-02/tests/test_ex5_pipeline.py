"""Exercise 5: Template Method pattern for the full pipeline."""

import pandas as pd
import pytest

from data_cleaning import CSVDataPipeline, DataPipeline, DropMissing


def test_pipeline_interface_is_abstract():
    with pytest.raises(TypeError):
        DataPipeline()


def test_run_calls_the_steps_in_order():
    class RecordingPipeline(DataPipeline):
        def __init__(self):
            self.calls = []

        def load(self):
            self.calls.append("load")
            return pd.DataFrame({"x": [1]})

        def clean(self, df):
            self.calls.append("clean")
            return df.assign(x=df["x"] + 1)

        def transform(self, df):
            self.calls.append("transform")
            return df.assign(x=df["x"] * 10)

        def save(self, df):
            self.calls.append("save")
            self.saved = df

    pipeline = RecordingPipeline()
    result = pipeline.run()

    assert pipeline.calls == ["load", "clean", "transform", "save"]
    assert result["x"].tolist() == [20]
    assert pipeline.saved is result


def test_csv_pipeline_cleans_transforms_and_saves(sample_csv, tmp_path):
    output = tmp_path / "out" / "cleaned.csv"
    pipeline = CSVDataPipeline(
        sample_csv,
        output,
        transforms=[
            "remove_duplicates",
            "standardize_text",
            ("normalize", {"columns": ["age", "score"]}),
        ],
    )

    result = pipeline.run()
    saved = pd.read_csv(output)

    assert result.isna().sum().sum() == 0
    assert len(result) == 7
    assert result["name"].tolist()[0] == "alice"
    assert result["age"].min() == 0.0
    assert result["age"].max() == 1.0
    assert result["id"].tolist() == list(range(1, 8))
    pd.testing.assert_frame_equal(saved, result, check_dtype=False)


def test_csv_pipeline_uses_the_given_strategy(sample_csv, tmp_path):
    pipeline = CSVDataPipeline(
        sample_csv, tmp_path / "out.csv", strategy=DropMissing()
    )

    assert pipeline.run()["name"].tolist() == ["Alice", "Eva"]


def test_csv_pipeline_rejects_an_unknown_transform(sample_csv, tmp_path):
    with pytest.raises(ValueError):
        CSVDataPipeline(sample_csv, tmp_path / "out.csv", transforms=["sort"])
