import numpy as np
import pandas as pd
import pytest
import xarray as xr
import arviz as az

from src.change_point import (
    build_single_switchpoint_model,
    extract_switchpoint_summary,
    compute_regime_means,
    run_sampler,
    MIN_OBSERVATIONS,
)
from src.exceptions import DataValidationError


@pytest.fixture
def valid_prices():
    """A synthetic price series long enough for the model."""
    rng = np.random.default_rng(0)
    # First half around 50, second half around 80 — a clear level shift
    prices = np.concatenate([
        rng.normal(50, 3, 50),
        rng.normal(80, 3, 50),
    ])
    return pd.Series(prices)


@pytest.fixture
def valid_dates(valid_prices):
    return pd.Series(pd.date_range("1990-01-01", periods=len(valid_prices), freq="D"))


@pytest.fixture
def mock_idata(valid_prices):
    n = len(valid_prices)
    chains, draws = 2, 100

    rng = np.random.default_rng(1)

    # tau concentrates around the true break at index 50
    tau_samples = rng.integers(48, 53, size=(chains, draws))

    # mu_1 ~ N(50, 1), mu_2 ~ N(80, 1)
    mu1_samples = rng.normal(50, 1, size=(chains, draws))
    mu2_samples = rng.normal(80, 1, size=(chains, draws))

    posterior = xr.Dataset(
        {
            "tau": (["chain", "draw"], tau_samples),
            "mu_1": (["chain", "draw"], mu1_samples),
            "mu_2": (["chain", "draw"], mu2_samples),
        }
    )
    return az.InferenceData(posterior=posterior)


def test_build_model_raises_on_too_few_observations(valid_dates):
    short = pd.Series([50.0] * (MIN_OBSERVATIONS - 1))
    short_dates = valid_dates.iloc[: len(short)]
    with pytest.raises(DataValidationError, match="at least"):
        build_single_switchpoint_model(short, short_dates)


def test_build_model_raises_on_length_mismatch(valid_prices, valid_dates):
    with pytest.raises(DataValidationError, match="same length"):
        build_single_switchpoint_model(valid_prices, valid_dates.iloc[:10])


def test_build_model_returns_pymc_model(valid_prices, valid_dates):
    import pymc as pm

    model = build_single_switchpoint_model(valid_prices, valid_dates)
    assert isinstance(model, pm.Model)


def test_build_model_has_expected_variables(valid_prices, valid_dates):
    model = build_single_switchpoint_model(valid_prices, valid_dates)
    var_names = {v.name for v in model.free_RVs}
    assert "tau" in var_names
    assert "mu_1" in var_names
    assert "mu_2" in var_names
    assert "sigma" in var_names



def test_run_sampler_raises_on_bad_draws(valid_prices, valid_dates):
    model = build_single_switchpoint_model(valid_prices, valid_dates)
    with pytest.raises(DataValidationError, match="draws"):
        run_sampler(model, draws=0)


def test_run_sampler_raises_on_bad_tune(valid_prices, valid_dates):
    model = build_single_switchpoint_model(valid_prices, valid_dates)
    with pytest.raises(DataValidationError, match="tune"):
        run_sampler(model, tune=-1)


def test_run_sampler_raises_on_bad_chains(valid_prices, valid_dates):
    model = build_single_switchpoint_model(valid_prices, valid_dates)
    with pytest.raises(DataValidationError, match="chains"):
        run_sampler(model, chains=0)


def test_extract_switchpoint_summary_returns_expected_keys(mock_idata, valid_dates):
    result = extract_switchpoint_summary(mock_idata, valid_dates)
    assert set(result.keys()) == {"map_index", "map_date", "hdi_low_date", "hdi_high_date"}


def test_extract_switchpoint_summary_map_near_true_break(mock_idata, valid_dates):
    result = extract_switchpoint_summary(mock_idata, valid_dates)
    # MAP index should be within 3 of the true break at index 50
    assert abs(result["map_index"] - 50) <= 3


def test_extract_switchpoint_summary_raises_without_tau(valid_dates):
    # idata with no 'tau' variable
    bad_idata = az.InferenceData(
        posterior=xr.Dataset({"mu_1": (["chain", "draw"], np.ones((2, 10)))})
    )
    with pytest.raises(DataValidationError, match="tau"):
        extract_switchpoint_summary(bad_idata, valid_dates)


def test_compute_regime_means_returns_expected_keys(mock_idata):
    result = compute_regime_means(mock_idata)
    assert set(result.keys()) == {"mu_1_mean", "mu_2_mean", "mu_1_hdi", "mu_2_hdi", "pct_change"}


def test_compute_regime_means_values_are_plausible(mock_idata):
    result = compute_regime_means(mock_idata)
    # mu_1 centred at 50, mu_2 centred at 80 -> ~60 % increase
    assert 45 < result["mu_1_mean"] < 55
    assert 75 < result["mu_2_mean"] < 85
    assert result["pct_change"] > 0       # price increased


def test_compute_regime_means_raises_without_mu_variables(mock_idata):
    bad_idata = az.InferenceData(
        posterior=xr.Dataset({"tau": (["chain", "draw"], np.ones((2, 10)))})
    )
    with pytest.raises(DataValidationError, match="mu_1"):
        compute_regime_means(bad_idata)
