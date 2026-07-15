import os
import logging
import pandas as pd
from src.exceptions import DataLoadError, DataValidationError

logger = logging.getLogger(__name__)


def load_event_data(filepath: str) -> pd.DataFrame:
    if not os.path.exists(filepath):
        raise DataLoadError(f"Event file not found: {filepath}")

    try:
        df = pd.read_csv(filepath)
    except Exception as e:
        raise DataLoadError(f"Failed to load event CSV: {str(e)}") from e

    # Validate columns
    required_cols = ["date", "event", "category", "description"]
    for col in required_cols:
        if col not in df.columns:
            raise DataValidationError(f"missing required column: {col}")

    # Parse dates — raise on any unparsable value so the caller is not silently given bad data
    parsed_dates = pd.to_datetime(df["date"], errors="coerce", format="mixed")
    if parsed_dates.isna().any():
        num_invalid = parsed_dates.isna().sum()
        bad_values = df.loc[parsed_dates.isna(), "date"].tolist()
        raise DataValidationError(
            f"{num_invalid} date value(s) could not be parsed: {bad_values}"
        )
    df["date"] = parsed_dates

    # Log warning if too few events 
    if len(df) < 10:
        logger.warning(f"Loaded only {len(df)} events from the CSV.")

    # Sort chronologically
    df = df.sort_values(by="date").reset_index(drop=True)

    return df
