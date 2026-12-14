"""Exercise 5: the full cleaning pipeline, using the Template Method.

``DataPipeline.run`` fixes the order of the steps: load, clean,
transform, save. Subclasses decide how each step is done.
"""

from abc import ABC, abstractmethod
from collections.abc import Sequence
from pathlib import Path

import pandas as pd

from .decorators import log_action, log_time
from .reader import CSVReader
from .strategies import DataCleaner, FillMean, MissingValueStrategy
from .transforms import DataTransform, TransformFactory

# A transform step is a factory name, or a (name, options) pair such as
# ("normalize", {"columns": ["age"]}).
TransformStep = str | tuple[str, dict]


class DataPipeline(ABC):
    """Skeleton of every pipeline. Subclasses fill in the four steps."""

    @log_action
    @log_time
    def run(self) -> pd.DataFrame:
        """The template method: run the steps in a fixed order."""
        df = self.load()
        df = self.clean(df)
        df = self.transform(df)
        self.save(df)
        return df

    @abstractmethod
    def load(self) -> pd.DataFrame: ...

    @abstractmethod
    def clean(self, df: pd.DataFrame) -> pd.DataFrame: ...

    @abstractmethod
    def transform(self, df: pd.DataFrame) -> pd.DataFrame: ...

    @abstractmethod
    def save(self, df: pd.DataFrame) -> None: ...


class CSVDataPipeline(DataPipeline):
    """Read a CSV file, clean it, transform it and write the result.

    ``strategy`` handles missing values (``FillMean`` by default).
    ``transforms`` lists the transform steps, run in order.
    """

    def __init__(
        self,
        input_path: str | Path,
        output_path: str | Path,
        strategy: MissingValueStrategy | None = None,
        transforms: Sequence[TransformStep] = (),
    ) -> None:
        self.reader = CSVReader(input_path)
        self.output_path = Path(output_path)
        self.cleaner = DataCleaner(strategy or FillMean())
        self.transforms: list[DataTransform] = [
            self._build_transform(step) for step in transforms
        ]

    @staticmethod
    def _build_transform(step: TransformStep) -> DataTransform:
        if isinstance(step, str):
            return TransformFactory.create(step)
        name, options = step
        return TransformFactory.create(name, **options)

    def load(self) -> pd.DataFrame:
        return self.reader.read()

    def clean(self, df: pd.DataFrame) -> pd.DataFrame:
        return self.cleaner.clean(df)

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        for transform in self.transforms:
            df = transform.apply(df)
        return df

    def save(self, df: pd.DataFrame) -> None:
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(self.output_path, index=False)
