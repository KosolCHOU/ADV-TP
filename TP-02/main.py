"""Run exercises 1 to 5 on data/sample_data.csv.

Usage (from the TP-02 folder):  python main.py
"""

from pathlib import Path

import pandas as pd

from data_cleaning import (
    CSVDataPipeline,
    CSVReader,
    DataCleaner,
    DropMissing,
    FillMean,
    FillMode,
    TransformFactory,
)

HERE = Path(__file__).resolve().parent
INPUT_FILE = HERE / "data" / "sample_data.csv"
OUTPUT_FILE = HERE / "output" / "cleaned_sample_data.csv"
MEASUREMENT_COLUMNS = ["age", "height_cm", "weight_kg", "score"]


def heading(title: str) -> None:
    print(f"\n{'=' * 70}\n{title}\n{'=' * 70}")


def exercise_1() -> pd.DataFrame:
    heading("Exercise 1: CSVReader")
    reader = CSVReader(INPUT_FILE)
    df = reader.read()
    print(f"\nRead {len(df)} rows and {len(df.columns)} columns.")
    print("\nFirst 3 rows:")
    reader.preview(3)
    print("\nMissing values per column:")
    print(df.isna().sum().to_string())
    return df


def exercise_2(df: pd.DataFrame) -> None:
    heading("Exercise 2: Strategy pattern for missing values")
    cleaner = DataCleaner(DropMissing())
    for strategy in (DropMissing(), FillMean(), FillMode()):
        cleaner.strategy = strategy  # switch strategy, same cleaner
        result = cleaner.clean(df)
        print(
            f"\n{type(strategy).__name__}: {len(result)} rows, "
            f"{int(result.isna().sum().sum())} missing values left"
        )
        print(result.to_string())


def exercise_3() -> None:
    heading("Exercise 3: decorators")
    print(
        "The [LOG] and [TIME] lines above come from @log_action and "
        "@log_time,\nwhich wrap CSVReader.read and DataCleaner.clean."
    )


def exercise_4(df: pd.DataFrame) -> None:
    heading("Exercise 4: Factory pattern for transformations")
    print(f"Available transforms: {TransformFactory.available()}")
    filled = FillMean().handle(df)
    steps = [
        ("remove_duplicates", {}),
        ("standardize_text", {}),
        ("normalize", {"columns": MEASUREMENT_COLUMNS}),
    ]
    for name, options in steps:
        transform = TransformFactory.create(name, **options)
        result = transform.apply(filled)
        print(f"\n{name} -> {type(transform).__name__}")
        print(result.head(3).to_string())


def exercise_5() -> None:
    heading("Exercise 5: full pipeline (Template Method)")
    pipeline = CSVDataPipeline(
        INPUT_FILE,
        OUTPUT_FILE,
        strategy=FillMean(),
        transforms=[
            "remove_duplicates",
            "standardize_text",
            ("normalize", {"columns": MEASUREMENT_COLUMNS}),
        ],
    )
    result = pipeline.run()
    print(f"\nSaved {len(result)} rows to {OUTPUT_FILE.relative_to(HERE)}")
    print(result.round(3).to_string())


def main() -> None:
    pd.set_option("display.width", 120)
    df = exercise_1()
    exercise_2(df)
    exercise_3()
    exercise_4(df)
    exercise_5()


if __name__ == "__main__":
    main()
