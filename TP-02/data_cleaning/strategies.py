"""Exercise 2: the Strategy pattern for handling missing values.

Every strategy has the same method, ``handle(df)``, so ``DataCleaner``
can use any of them, and a new one can be added without changing
``DataCleaner``.
"""

from abc import ABC, abstractmethod

import pandas as pd

from .decorators import log_action, log_time


class MissingValueStrategy(ABC):
    """Interface: one way of dealing with missing values."""

    @abstractmethod
    def handle(self, df: pd.DataFrame) -> pd.DataFrame:
        """Return a new DataFrame; the input is left unchanged."""


class DropMissing(MissingValueStrategy):
    """Remove every row that has at least one missing value."""

    def handle(self, df: pd.DataFrame) -> pd.DataFrame:
        return df.dropna()


class FillMean(MissingValueStrategy):
    """Fill missing numbers with their column's mean.

    Text columns are left as they are, because they have no mean.
    """

    def handle(self, df: pd.DataFrame) -> pd.DataFrame:
        return df.fillna(df.mean(numeric_only=True))


class FillMode(MissingValueStrategy):
    """Fill missing values with their column's most frequent value.

    Works for text and numbers. If no value repeats, pandas treats every
    value as a mode and this takes the first one in sorted order.
    """

    def handle(self, df: pd.DataFrame) -> pd.DataFrame:
        modes = df.mode(dropna=True)
        if modes.empty:
            return df.copy()
        return df.fillna(modes.iloc[0])


class DataCleaner:
    """Apply the chosen missing-value strategy to a DataFrame."""

    def __init__(self, strategy: MissingValueStrategy) -> None:
        self.strategy = strategy

    @property
    def strategy(self) -> MissingValueStrategy:
        return self._strategy

    @strategy.setter
    def strategy(self, strategy: MissingValueStrategy) -> None:
        if not isinstance(strategy, MissingValueStrategy):
            raise TypeError(
                "strategy must be a MissingValueStrategy, "
                f"not {type(strategy).__name__}"
            )
        self._strategy = strategy

    @log_action
    @log_time
    def clean(self, df: pd.DataFrame) -> pd.DataFrame:
        return self._strategy.handle(df)
