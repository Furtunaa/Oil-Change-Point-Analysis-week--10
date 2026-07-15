"""
test_data_loader.py

Tests for src.data_loader.load_price_data.

Covers:
- happy path (well-formed CSV loads cleanly)
- missing file
- empty file
- missing required columns
- messy data (bad dates, bad prices, duplicates) is cleaned, not crashed on
"""

import pandas as pd
import pytest

from src.data_loader import load_price_data
from src.exceptions import DataLoadError, DataValidationError


def test_load_price_data_happy_path(valid_price_csv):
    df = load_price_data(valid_price_csv)

    assert list(df.columns) == ["Date", "Price"]
    assert len(df) == 5
    assert pd.api.types.is_datetime64_any_dtype(df["Date"])
    assert pd.api.types.is_numeric_dtype(df["Price"])
    # Should be sorted chronologically
    assert df["Date"].is_monotonic_increasing


def test_load_price_data_missing_file_raises(tmp_path):
    missing_path = tmp_path / "does_not_exist.csv"
    with pytest.raises(DataLoadError, match="not found"):
        load_price_data(missing_path)


def test_load_price_data_empty_file_raises(tmp_path):
    empty_path = tmp_path / "empty.csv"
    empty_path.write_text("")
    with pytest.raises(DataLoadError):
        load_price_data(empty_path)


def test_load_price_data_missing_columns_raises(tmp_path):
    bad_path = tmp_path / "bad_columns.csv"
    bad_path.write_text("Timestamp,Value\n2020-01-01,50\n")
    with pytest.raises(DataValidationError, match="missing required column"):
        load_price_data(bad_path)


def test_load_price_data_cleans_messy_rows(messy_price_csv):
    df = load_price_data(messy_price_csv)

    # Of 5 raw rows: 1 bad date, 1 bad price, 1 duplicate date -> 2 clean rows remain
    assert len(df) == 2
    assert df["Date"].isna().sum() == 0
    assert df["Price"].isna().sum() == 0
    assert df["Date"].duplicated().sum() == 0


def test_load_price_data_all_invalid_raises(tmp_path):
    all_bad_path = tmp_path / "all_bad.csv"
    all_bad_path.write_text("Date,Price\nnot-a-date,not-a-number\n")
    with pytest.raises(DataValidationError, match="no valid rows"):
        load_price_data(all_bad_path)
