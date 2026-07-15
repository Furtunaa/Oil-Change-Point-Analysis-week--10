"""
Utility helpers that load data files for the Flask API.
All paths are resolved relative to the repository root (one level above dashboard/).
"""
import os
import pandas as pd

# Repo root: …/Week-10
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def load_price_df() -> pd.DataFrame:
    """Read the Brent oil price CSV and return a cleaned DataFrame."""
    path = os.path.join(BASE_DIR, "data", "BrentOilPrices.csv")
    df = pd.read_csv(path)

    # Keep only the columns we need
    df = df[["Date", "Price"]].copy()
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce", format="mixed")
    df["Price"] = pd.to_numeric(df["Price"], errors="coerce")
    df = df.dropna(subset=["Date", "Price"])
    df = df.drop_duplicates(subset=["Date"], keep="first")
    df = df.sort_values("Date").reset_index(drop=True)
    return df


def load_events_df() -> pd.DataFrame:
    """Read the events CSV and return a cleaned DataFrame."""
    path = os.path.join(BASE_DIR, "data", "events.csv")
    df = pd.read_csv(path)

    # Parse dates; drop rows that don't parse
    df["date"] = pd.to_datetime(df["date"], errors="coerce", format="mixed")
    df = df.dropna(subset=["date"])
    df = df.sort_values("date").reset_index(drop=True)
    return df


def load_inference_data():
    """Load the ArviZ InferenceData object saved by the notebook."""
    import arviz as az

    path = os.path.join(BASE_DIR, "notebooks", "idata_change_point.nc")
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Inference data not found at {path}. "
            "Run the change_point_model notebook first."
        )
    return az.from_netcdf(path)
