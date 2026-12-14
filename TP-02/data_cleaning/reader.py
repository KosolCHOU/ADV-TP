"""Exercise 1: a class that holds everything about reading one CSV file."""

from pathlib import Path

import pandas as pd

from .decorators import log_action, log_time


class CSVReader:
    """Read a CSV file into a pandas DataFrame and show its first rows."""

    def __init__(self, file_path: str | Path) -> None:
        self._file_path = Path(file_path)
        self._data: pd.DataFrame | None = None

    @property
    def file_path(self) -> Path:
        """The file this reader reads; set once in the constructor."""
        return self._file_path

    @property
    def data(self) -> pd.DataFrame:
        """The loaded data; the file is read on first use."""
        if self._data is None:
            self.read()
        return self._data

    @log_action
    @log_time
    def read(self, **read_csv_options) -> pd.DataFrame:
        """Load the CSV file. Options are passed to ``pandas.read_csv``."""
        self._data = pd.read_csv(self._file_path, **read_csv_options)
        return self._data

    def preview(self, n: int = 5) -> None:
        """Print the first ``n`` rows."""
        print(self.data.head(n).to_string())
