from pathlib import Path

import pandas as pd
import pytest

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@pytest.fixture
def sample_csv() -> Path:
    return DATA_DIR / "sample_data.csv"


@pytest.fixture
def sample_df(sample_csv: Path) -> pd.DataFrame:
    return pd.read_csv(sample_csv)
