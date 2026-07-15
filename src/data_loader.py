import os
import pandas as pd
from src.exceptions import DataLoadError, DataValidationError


def load_price_data(filepath: str) -> pd.DataFrame:
    if not os.path.exists(filepath):
        raise DataLoadError(f"File not found: {filepath}")

    if os.path.getsize(filepath) == 0:
        raise DataLoadError(f"File is empty: {filepath}")

    try:
        df = pd.read_csv(filepath)
    except Exception as e:
        raise DataLoadError(f"Failed to read CSV: {str(e)}") from e

    # Validate required columns
    required_cols = ["Date", "Price"]
    for col in required_cols:
        if col not in df.columns:
            raise DataValidationError(f"missing required column: {col}")

    # Keep only the target columns
    df = df[required_cols].copy()

    # Parse and clean Date
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce", format="mixed")

    # Parse and clean Price
    df["Price"] = pd.to_numeric(df["Price"], errors="coerce")

    # Drop rows where Date or Price is NaN
    df = df.dropna(subset=["Date", "Price"])

    # Drop duplicates by Date
    df = df.drop_duplicates(subset=["Date"], keep="first")

    # Validate that we have at least one valid row remaining
    if df.empty:
        raise DataValidationError("no valid rows remaining after cleaning")

    # Sort chronologically
    df = df.sort_values(by="Date").reset_index(drop=True)

    return df
