"""
test_eda.py

Tests for src.eda: log returns, stationarity testing, rolling volatility,
and trend summary.
"""

import numpy as np
import pandas as pd
import pytest

from src.eda import (
    compute_log_returns,
    test_stationarity,
    compute_rolling_volatility,
    summarize_trend,
)
from src.exceptions import DataValidationError


# --- compute_log_returns -------------------------------------------------

def test_compute_log_returns_happy_path(sample_price_series):
    returns = compute_log_returns(sample_price_series)

    # One fewer value than input, since the first day has no prior day
    assert len(returns) == len(sample_price_series) - 1
    # Manually check the first return
    expected_first = np.log(102.0) - np.log(100.0)
    assert returns.iloc[0] == pytest.approx(expected_first)


def test_compute_log_returns_rejects_non_positive_prices():
    prices = pd.Series([100.0, -5.0, 102.0])
    with pytest.raises(DataValidationError, match="non-positive"):
        compute_log_returns(prices)


def test_compute_log_returns_rejects_too_short_series():
    with pytest.raises(DataValidationError, match="at least 2"):
        compute_log_returns(pd.Series([100.0]))


# --- test_stationarity -----------------------------------------------------

def test_stationarity_detects_stationary_series():
    # White noise around zero should be stationary
    rng = np.random.default_rng(42)
    stationary_series = pd.Series(rng.normal(0, 1, 500))

    result = test_stationarity(stationary_series)

    assert result["is_stationary"] is True
    assert result["p_value"] < 0.05


def test_stationarity_detects_nonstationary_series():
    # A random walk (cumulative sum) is a classic non-stationary series
    rng = np.random.default_rng(42)
    random_walk = pd.Series(rng.normal(0, 1, 500)).cumsum()

    result = test_stationarity(random_walk)

    assert result["is_stationary"] is False


def test_stationarity_rejects_constant_series():
    constant_series = pd.Series([5.0] * 10)
    with pytest.raises(DataValidationError, match="constant"):
        test_stationarity(constant_series)


def test_stationarity_rejects_too_short_series():
    with pytest.raises(DataValidationError, match="at least 3"):
        test_stationarity(pd.Series([1.0, 2.0]))


# --- compute_rolling_volatility --------------------------------------------

def test_compute_rolling_volatility_happy_path(sample_price_series):
    vol = compute_rolling_volatility(sample_price_series, window=3)

    assert len(vol) == len(sample_price_series)
    # First (window - 1) entries should be NaN
    assert vol.iloc[:2].isna().all()
    assert not np.isnan(vol.iloc[-1])


def test_compute_rolling_volatility_rejects_window_too_large(sample_price_series):
    with pytest.raises(DataValidationError, match="larger than the series length"):
        compute_rolling_volatility(sample_price_series, window=100)


def test_compute_rolling_volatility_rejects_window_too_small(sample_price_series):
    with pytest.raises(DataValidationError, match="window must be"):
        compute_rolling_volatility(sample_price_series, window=1)


# --- summarize_trend ---------------------------------------------------------

def test_summarize_trend_happy_path(sample_price_series, sample_date_series):
    summary = summarize_trend(sample_price_series, sample_date_series)

    assert summary["start_price"] == 100.0
    assert summary["end_price"] == 112.0
    assert summary["pct_change"] == pytest.approx(12.0)
    assert summary["n_years"] > 0


def test_summarize_trend_rejects_mismatched_lengths(sample_price_series):
    short_dates = pd.Series(pd.date_range("2020-01-01", periods=3))
    with pytest.raises(DataValidationError, match="same length"):
        summarize_trend(sample_price_series, short_dates)
