"""A small CSV cleaning library built with OOP and design patterns."""

from .decorators import log_action, log_time
from .pipeline import CSVDataPipeline, DataPipeline
from .reader import CSVReader
from .strategies import (
    DataCleaner,
    DropMissing,
    FillMean,
    FillMode,
    MissingValueStrategy,
)
from .transforms import (
    DataTransform,
    NormalizeColumns,
    RemoveDuplicates,
    StandardizeText,
    TransformFactory,
)

__all__ = [
    "CSVDataPipeline",
    "CSVReader",
    "DataCleaner",
    "DataPipeline",
    "DataTransform",
    "DropMissing",
    "FillMean",
    "FillMode",
    "MissingValueStrategy",
    "NormalizeColumns",
    "RemoveDuplicates",
    "StandardizeText",
    "TransformFactory",
    "log_action",
    "log_time",
]
