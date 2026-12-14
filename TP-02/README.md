# TP-02: Cleaning Data with OOP and Design Patterns

**Course:** Advanced Programming for Data Science, AMS, Institute of Technology of Cambodia
**Lecturer:** VANN Visal
**Student:** CHOU Kosol

This folder holds a small CSV cleaning library and a script that runs it on `data/sample_data.csv`. Each exercise adds one class or pattern, and Exercise 5 combines them into a single pipeline.

## How to run

From the `TP-02` folder (Python 3.10 or newer):

```bash
pip install -r requirements.txt
python main.py          # runs exercises 1 to 5 and writes output/cleaned_sample_data.csv
python -m pytest        # 43 tests, one file per exercise
```

## Files

```
TP-02/
├── data/sample_data.csv          input: 7 people, 7 missing values
├── data_cleaning/                the library (one module per exercise)
│   ├── reader.py                 Ex 1  CSVReader
│   ├── strategies.py             Ex 2  MissingValueStrategy, DropMissing, FillMean, FillMode, DataCleaner
│   ├── decorators.py             Ex 3  log_action, log_time
│   ├── transforms.py             Ex 4  DataTransform, NormalizeColumns, RemoveDuplicates, StandardizeText, TransformFactory
│   └── pipeline.py               Ex 5  DataPipeline, CSVDataPipeline
├── main.py                       demo of every exercise
├── output/cleaned_sample_data.csv  result of the pipeline
└── tests/                        test_ex1_reader.py … test_ex5_pipeline.py
```

## Exercise 1: CSVReader (OOP foundation)

`CSVReader(file_path)` keeps the path and the loaded data in private attributes (`_file_path`, `_data`). Other code reaches them only through read-only properties. This is encapsulation: other code can't change the path or replace the data by accident.

- `read()` loads the file with `pandas.read_csv` and returns the DataFrame.
- `preview(n)` prints the first `n` rows, reading the file first if needed.

## Exercise 2: missing values (Strategy pattern)

`MissingValueStrategy` is an abstract class with one method, `handle(df)`. Each subclass handles missing values in its own way:

| Strategy | What it does | Rows left | Missing left |
|---|---|---|---|
| `DropMissing` | removes every row with a missing value | 2 of 7 | 0 |
| `FillMean` | fills numeric columns with their mean (age 30.25, height 167, weight 70, score 86) | 7 | 0 |
| `FillMode` | fills each column with its most frequent value | 7 | 0 |

`DataCleaner(strategy).clean(df)` calls `strategy.handle(df)` without knowing which strategy it holds. That is polymorphism. The strategy can be swapped at any time (`cleaner.strategy = FillMode()`), and a new strategy needs no change to `DataCleaner`.

In this dataset no age, height, weight or score appears twice, so every value counts as a mode. `FillMode` then uses the smallest one, for example age 27. That is why `FillMean` is used in the final pipeline: dropping rows would lose 5 of the 7 people.

## Exercise 3: logging and timing (Decorator pattern)

- `@log_action` prints `[LOG] Starting …` and `[LOG] Finished …`, or `… failed` before re-raising an error.
- `@log_time` prints `[TIME] … took 0.0012 s`.

Both use `functools.wraps`, so the wrapped method keeps its name and docstring. They are applied to `CSVReader.read`, `DataCleaner.clean` and `DataPipeline.run`. Logging and timing were added without changing the code inside those methods, which is the Open/Closed Principle.

## Exercise 4: transformations (Factory pattern)

`DataTransform` is an abstract class with `apply(df)`. Its subclasses are:

- `NormalizeColumns(columns=None)`: min-max scaling to 0–1. By default it scales every numeric column; pass `columns` to choose.
- `RemoveDuplicates(subset=None)`: drops repeated rows and renumbers the index.
- `StandardizeText(case="lower")`: trims spaces, collapses repeated spaces and sets one case in text columns.

`TransformFactory.create("normalize", columns=["age"])` returns the right object from a string, so calling code never names the concrete classes. `TransformFactory.register(name, cls)` adds a new transformation without editing the factory.

## Exercise 5: full pipeline (Template Method pattern)

`DataPipeline.run()` fixes the order of the steps: `load()`, then `clean()`, `transform()` and `save()`. The four steps are abstract. `CSVDataPipeline` implements them with the earlier classes:

| Step | Implemented with |
|---|---|
| `load()` | `CSVReader.read()` |
| `clean()` | `DataCleaner` with the chosen strategy (default `FillMean`) |
| `transform()` | the transformations from `TransformFactory`, in the order given |
| `save()` | `DataFrame.to_csv` (creates the output folder) |

```python
pipeline = CSVDataPipeline(
    "data/sample_data.csv",
    "output/cleaned_sample_data.csv",
    strategy=FillMean(),
    transforms=[
        "remove_duplicates",
        "standardize_text",
        ("normalize", {"columns": ["age", "height_cm", "weight_kg", "score"]}),
    ],
)
cleaned = pipeline.run()
```

Result (rounded here; the CSV keeps full precision):

| id | name | age | height_cm | weight_kg | city | score |
|---|---|---|---|---|---|---|
| 1 | alice | 0.250 | 0.333 | 0.433 | new york | 0.588 |
| 2 | bob | 0.406 | 0.800 | 0.500 | los angeles | 0.882 |
| 3 | charlie | 1.000 | 0.533 | 0.567 | chicago | 0.647 |
| 4 | david | 0.406 | 0.467 | 0.833 | houston | 0.000 |
| 5 | eva | 0.000 | 0.000 | 0.000 | new york | 0.765 |
| 6 | frank | 0.375 | 1.000 | 1.000 | los angeles | 0.647 |
| 7 | grace | 0.406 | 0.133 | 0.167 | chicago | 1.000 |

The `id` column is not normalized, because it is a label, not a measurement. The data had no duplicate rows, so `remove_duplicates` kept all 7.

## Design choices

- Every strategy and transformation returns a new DataFrame and leaves its input unchanged, so steps can be chained and tested one at a time.
- `CSVDataPipeline` builds its transformations in the constructor, so an unknown name fails before any file is read.
- The code follows PEP 8: it is checked with `ruff check` and formatted with `ruff format`, at a 79-character line length (see `pyproject.toml`). It works with pandas 2.2 and pandas 3.
