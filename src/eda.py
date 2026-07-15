import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import adfuller
from src.exceptions import DataValidationError


def compute_log_returns(prices: pd.Series) -> pd.Series:
    if len(prices) < 2:
        raise DataValidationError("Prices series must contain at least 2 entries to compute returns.")

    if (prices <= 0).any():
        raise DataValidationError("Prices must be strictly positive (non-positive prices found).")

    log_prices = np.log(prices)
    return log_prices.diff().dropna()


def test_stationarity(series: pd.Series) -> dict:
    if len(series) < 3:
        raise DataValidationError("Series length must be at least 3 to perform stationarity test.")

    if series.nunique() <= 1:
        raise DataValidationError("Cannot test stationarity on a constant series.")

    result = adfuller(series)
    p_value = float(result[1])
    is_stationary = p_value < 0.05

    return {
        "is_stationary": is_stationary,
        "p_value": p_value
    }


test_stationarity.__test__ = False


def compute_rolling_volatility(prices: pd.Series, window: int) -> pd.Series:
    if window < 2:
        raise DataValidationError("window must be at least 2.")

    if window > len(prices):
        raise DataValidationError("window cannot be larger than the series length.")

    return prices.rolling(window=window).std()


def summarize_trend(prices: pd.Series, dates: pd.Series) -> dict:
    if len(prices) != len(dates):
        raise DataValidationError("prices and dates must have the same length.")

    # Standardize to pandas datetime to ensure date math works
    dates_dt = pd.to_datetime(dates)

    start_price = float(prices.iloc[0])
    end_price = float(prices.iloc[-1])
    pct_change = float(((end_price - start_price) / start_price) * 100.0)

    # Time span in years
    time_delta = dates_dt.iloc[-1] - dates_dt.iloc[0]
    n_years = float(time_delta.days / 365.25)

    return {
        "start_price": start_price,
        "end_price": end_price,
        "pct_change": pct_change,
        "n_years": n_years
    }

