"""Exercise 3: logging and timing decorators."""

import pytest

from data_cleaning import CSVReader, DataCleaner, FillMean
from data_cleaning.decorators import log_action, log_time


def test_log_action_prints_start_and_finish(capsys):
    @log_action
    def add(a, b):
        return a + b

    assert add(2, 3) == 5
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].startswith("[LOG] Starting")
    assert "add" in lines[0]
    assert lines[-1].startswith("[LOG] Finished")


def test_log_action_reports_a_failure_and_reraises(capsys):
    @log_action
    def broken():
        raise ValueError("bad data")

    with pytest.raises(ValueError, match="bad data"):
        broken()
    printed = capsys.readouterr().out
    assert "failed" in printed
    assert "Finished" not in printed


def test_log_time_prints_the_execution_time(capsys):
    @log_time
    def square(x):
        return x * x

    assert square(4) == 16
    printed = capsys.readouterr().out
    assert printed.startswith("[TIME]")
    assert "square took" in printed
    assert printed.rstrip().endswith("s")


def test_decorators_keep_the_function_name():
    @log_action
    @log_time
    def clean_data():
        """Docstring stays."""

    assert clean_data.__name__ == "clean_data"
    assert clean_data.__doc__ == "Docstring stays."


def test_reader_and_cleaner_methods_are_decorated(
    sample_csv, sample_df, capsys
):
    CSVReader(sample_csv).read()
    DataCleaner(FillMean()).clean(sample_df)
    printed = capsys.readouterr().out

    assert "[LOG] Starting CSVReader.read" in printed
    assert "[TIME] CSVReader.read took" in printed
    assert "[LOG] Finished DataCleaner.clean" in printed
    assert "[TIME] DataCleaner.clean took" in printed
