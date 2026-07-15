"""
conftest.py

Shared pytest fixtures. Kept separate from individual test files so
multiple test modules can reuse the same synthetic data without
duplicating setup code.
"""

import pandas as pd
import pytest


@pytest.fixture
def valid_price_csv(tmp_path):
    """Write a small, well-formed price CSV and return its path."""
    content = (
        "Date,Price\n"
        "20-May-87,18.63\n"
        "21-May-87,18.45\n"
        "22-May-87,18.55\n"
        "25-May-87,18.60\n"
        "26-May-87,18.63\n"
    )
    path = tmp_path / "prices.csv"
    path.write_text(content)
    return path


@pytest.fixture
def messy_price_csv(tmp_path):
    """Write a price CSV containing a bad date, a bad price, and a duplicate."""
    content = (
        "Date,Price\n"
        "20-May-87,18.63\n"
        "not-a-date,18.45\n"
        "22-May-87,not-a-number\n"
        "25-May-87,18.60\n"
        "25-May-87,18.60\n"  # duplicate date
    )
    path = tmp_path / "messy_prices.csv"
    path.write_text(content)
    return path


@pytest.fixture
def valid_events_csv(tmp_path):
    """Write a small, well-formed events CSV and return its path."""
    content = (
        "date,event,category,description\n"
        "2020-04-12,OPEC+ record cut,OPEC Policy,Coordinated cut in response to COVID-19.\n"
        "2022-02-24,Russia invades Ukraine,Conflict,Sanctions on Russian energy exports.\n"
    )
    path = tmp_path / "events.csv"
    path.write_text(content)
    return path


@pytest.fixture
def sample_price_series():
    """A short synthetic price series for EDA function tests."""
    return pd.Series([100.0, 102.0, 101.0, 105.0, 110.0, 108.0, 112.0])


@pytest.fixture
def sample_date_series():
    return pd.Series(pd.date_range("2020-01-01", periods=7, freq="D"))
