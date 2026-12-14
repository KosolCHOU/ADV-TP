"""Exercise 4: data transformations created by a factory.

Code that needs a transformation asks ``TransformFactory`` for it by
name, so it does not depend on the concrete classes. A new
transformation is added with ``TransformFactory.register``.
"""

from abc import ABC, abstractmethod

import pandas as pd
from pandas.api.types import infer_dtype


class DataTransform(ABC):
    """Interface: one change applied to a whole DataFrame."""

    @abstractmethod
    def apply(self, df: pd.DataFrame) -> pd.DataFrame:
        """Return a new DataFrame; the input is left unchanged."""


class NormalizeColumns(DataTransform):
    """Min-max scale numeric columns to the range 0 to 1.

    ``columns`` picks the columns; by default every numeric column is
    scaled. A column whose values are all equal becomes 0.
    Missing values stay missing.
    """

    def __init__(self, columns: list[str] | None = None) -> None:
        self.columns = columns

    def apply(self, df: pd.DataFrame) -> pd.DataFrame:
        if self.columns is None:
            columns = list(df.select_dtypes(include="number").columns)
        else:
            columns = list(self.columns)
            unknown = [name for name in columns if name not in df.columns]
            if unknown:
                raise ValueError(f"Columns not in the data: {unknown}")

        result = df.copy()
        for name in columns:
            low, high = result[name].min(), result[name].max()
            spread = high - low
            if spread == 0:
                result[name] = result[name].where(result[name].isna(), 0.0)
            else:
                result[name] = (result[name] - low) / spread
        return result


class RemoveDuplicates(DataTransform):
    """Remove repeated rows, keeping the first one.

    ``subset`` compares only those columns; by default whole rows are
    compared.
    """

    def __init__(self, subset: list[str] | None = None) -> None:
        self.subset = subset

    def apply(self, df: pd.DataFrame) -> pd.DataFrame:
        return df.drop_duplicates(subset=self.subset).reset_index(drop=True)


class StandardizeText(DataTransform):
    """Make text consistent: trim, collapse spaces and set one case.

    ``case`` is "lower" (default), "upper", "title" or None to keep the
    case. Only text columns change.
    """

    CASES = ("lower", "upper", "title", None)

    def __init__(self, case: str | None = "lower") -> None:
        if case not in self.CASES:
            raise ValueError(f"case must be one of {self.CASES}")
        self.case = case

    def apply(self, df: pd.DataFrame) -> pd.DataFrame:
        result = df.copy()
        for name in result.columns:
            # Text columns only; missing values are ignored when checking.
            if infer_dtype(result[name], skipna=True) != "string":
                continue
            text = (
                result[name].str.strip().str.replace(r"\s+", " ", regex=True)
            )
            if self.case is not None:
                text = getattr(text.str, self.case)()
            result[name] = text
        return result


class TransformFactory:
    """Create transformation objects from a name such as "normalize"."""

    _registry: dict[str, type[DataTransform]] = {
        "normalize": NormalizeColumns,
        "remove_duplicates": RemoveDuplicates,
        "standardize_text": StandardizeText,
    }

    @classmethod
    def create(cls, name: str, **options) -> DataTransform:
        """Return a new transformation; ``options`` go to its constructor."""
        key = name.strip().lower()
        if key not in cls._registry:
            raise ValueError(
                f"Unknown transform {name!r}. "
                f"Choose one of: {', '.join(cls.available())}"
            )
        return cls._registry[key](**options)

    @classmethod
    def register(cls, name: str, transform_class: type[DataTransform]) -> None:
        """Add a new transformation without editing this class."""
        if not (
            isinstance(transform_class, type)
            and issubclass(transform_class, DataTransform)
        ):
            raise TypeError("transform_class must subclass DataTransform")
        cls._registry[name.strip().lower()] = transform_class

    @classmethod
    def available(cls) -> list[str]:
        return sorted(cls._registry)
