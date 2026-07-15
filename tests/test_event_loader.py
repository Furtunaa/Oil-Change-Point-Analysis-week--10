"""
test_event_loader.py

Tests for src.event_loader.load_event_data.
"""

import pytest

from src.event_loader import load_event_data
from src.exceptions import DataLoadError, DataValidationError


def test_load_event_data_happy_path(valid_events_csv):
    df = load_event_data(valid_events_csv)

    assert len(df) == 2
    assert list(df.columns) == ["date", "event", "category", "description"]
    assert df["date"].is_monotonic_increasing


def test_load_event_data_missing_file_raises(tmp_path):
    with pytest.raises(DataLoadError):
        load_event_data(tmp_path / "missing.csv")


def test_load_event_data_missing_columns_raises(tmp_path):
    path = tmp_path / "bad_events.csv"
    path.write_text("when,what\n2020-01-01,Something happened\n")
    with pytest.raises(DataValidationError, match="missing required column"):
        load_event_data(path)


def test_load_event_data_bad_date_raises(tmp_path):
    path = tmp_path / "bad_dates.csv"
    path.write_text(
        "date,event,category,description\n"
        "not-a-date,Something,Conflict,Some description\n"
    )
    with pytest.raises(DataValidationError, match="could not be parsed"):
        load_event_data(path)


def test_load_event_data_warns_if_too_few_events(valid_events_csv, caplog):
    with caplog.at_level("WARNING"):
        load_event_data(valid_events_csv)
    assert any("only 2 event" in message for message in caplog.messages)
