from pathlib import Path

import pytest

from shelfcheck import report, sales

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def root():
    return ROOT


@pytest.fixture(scope="session")
def cfg():
    return report.config(ROOT)


@pytest.fixture(scope="session")
def shops():
    return sales.load_all(ROOT / "data" / "sales.csv.gz")
