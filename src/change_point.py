import numpy as np
import pandas as pd

from src.exceptions import DataValidationError

MIN_OBSERVATIONS = 30   


def _validate_prices_dates(prices: pd.Series, dates: pd.Series) -> None:
    if len(prices) != len(dates):
        raise DataValidationError(
            "prices and dates must have the same length."
        )
    if len(prices) < MIN_OBSERVATIONS:
        raise DataValidationError(
            f"Need at least {MIN_OBSERVATIONS} observations to fit a "
            f"change-point model; got {len(prices)}."
        )



def build_single_switchpoint_model(prices: pd.Series, dates: pd.Series):
    import pymc as pm

    _validate_prices_dates(prices, dates)

    price_array = prices.to_numpy(dtype=float)
    n = len(price_array)
    prior_mu = float(price_array.mean())
    prior_sd = float(price_array.std())

    with pm.Model() as model:
        # Switch point: any trading day in the dataset is equally likely
        tau = pm.DiscreteUniform("tau", lower=0, upper=n - 1)

        # Mean price before and after the switch point
        mu_1 = pm.Normal("mu_1", mu=prior_mu, sigma=prior_sd)
        mu_2 = pm.Normal("mu_2", mu=prior_mu, sigma=prior_sd)

        # Observation noise (always positive)
        sigma = pm.HalfNormal("sigma", sigma=prior_sd)

        # --- switch function ---
        # For each time index t, select mu_1 if t < tau else mu_2
        idx = np.arange(n)
        mu = pm.math.switch(tau > idx, mu_1, mu_2)

        # --- likelihood ---
        obs = pm.Normal("obs", mu=mu, sigma=sigma, observed=price_array)   # noqa: F841

    return model


def run_sampler(
    model,
    draws: int = 1000,
    tune: int = 1000,
    chains: int = 2,
    random_seed: int = 42,
):
    import pymc as pm

    for name, val in [("draws", draws), ("tune", tune), ("chains", chains)]:
        if not isinstance(val, int) or val < 1:
            raise DataValidationError(
                f"'{name}' must be a positive integer; got {val!r}."
            )

    with model:
        idata = pm.sample(
            draws=draws,
            tune=tune,
            chains=chains,
            random_seed=random_seed,
            progressbar=True,
            return_inferencedata=True,
        )
    return idata


def extract_switchpoint_summary(idata, dates: pd.Series) -> dict:
    import arviz as az

    if "tau" not in idata.posterior:
        raise DataValidationError(
            "'tau' variable not found in posterior. "
            "Did you use build_single_switchpoint_model?"
        )

    dates_idx = pd.to_datetime(dates).reset_index(drop=True)

    # Flatten all chain/draw samples of tau into one array
    tau_samples = idata.posterior["tau"].values.flatten()

    # Most likely index = mode of the discrete posterior
    map_index = int(np.bincount(tau_samples.astype(int)).argmax())

    # HDI on the integer indices, then map back to dates
    hdi = az.hdi(idata, var_names=["tau"], hdi_prob=0.94)
    low_idx  = int(hdi["tau"].values[0])
    high_idx = int(hdi["tau"].values[1])

    return {
        "map_index":     map_index,
        "map_date":      dates_idx.iloc[map_index],
        "hdi_low_date":  dates_idx.iloc[low_idx],
        "hdi_high_date": dates_idx.iloc[high_idx],
    }


def compute_regime_means(idata) -> dict:
    import arviz as az

    for var in ("mu_1", "mu_2"):
        if var not in idata.posterior:
            raise DataValidationError(
                f"'{var}' not found in posterior. "
                "Did you use build_single_switchpoint_model?"
            )

    mu1_samples = idata.posterior["mu_1"].values.flatten()
    mu2_samples = idata.posterior["mu_2"].values.flatten()

    mu1_mean = float(mu1_samples.mean())
    mu2_mean = float(mu2_samples.mean())

    hdi_all = az.hdi(idata, var_names=["mu_1", "mu_2"], hdi_prob=0.94)

    mu1_hdi = (float(hdi_all["mu_1"].values[0]), float(hdi_all["mu_1"].values[1]))
    mu2_hdi = (float(hdi_all["mu_2"].values[0]), float(hdi_all["mu_2"].values[1]))

    pct_change = float((mu2_mean - mu1_mean) / abs(mu1_mean) * 100)

    return {
        "mu_1_mean":  mu1_mean,
        "mu_2_mean":  mu2_mean,
        "mu_1_hdi":   mu1_hdi,
        "mu_2_hdi":   mu2_hdi,
        "pct_change": pct_change,
    }
