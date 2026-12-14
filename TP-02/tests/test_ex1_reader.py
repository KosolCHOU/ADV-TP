"""Exercise 1: CSVReader."""

import pandas as pd
import pytest

from data_cleaning import CSVReader


def test_read_loads_the_csv_into_a_dataframe(sample_csv):
    df = CSVReader(sample_csv).read()

    assert isinstance(df, pd.DataFrame)
    assert df.shape == (7, 7)
    assert list(df.columns) == [
        "id",
        "name",
        "age",
        "height_cm",
        "weight_kg",
        "city",
        "score",
    ]
    assert df.isna().sum().to_dict() == {
        "id": 0,
        "name": 0,
        "age": 3,
        "height_cm": 1,
        "weight_kg": 1,
        "city": 0,
        "score": 2,
    }


def test_read_keeps_the_data_on_the_reader(sample_csv):
    reader = CSVReader(sample_csv)
    df = reader.read()

    assert reader.data is df


def test_file_path_is_read_only(sample_csv):
    reader = CSVReader(sample_csv)

    assert reader.file_path == sample_csv
    with pytest.raises(AttributeError):
        reader.file_path = "other.csv"


def test_preview_prints_the_top_n_rows(sample_csv, capsys):
    reader = CSVReader(sample_csv)
    reader.read()
    capsys.readouterr()  # discard the decorator output from read()

    reader.preview(2)
    printed = capsys.readouterr().out

    assert "Alice" in printed
    assert "Bob" in printed
    assert "Charlie" not in printed


def test_preview_reads_the_file_if_needed(sample_csv, capsys):
    CSVReader(sample_csv).preview(1)

    assert "Alice" in capsys.readouterr().out


def test_missing_file_raises_file_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        CSVReader(tmp_path / "missing.csv").read()
