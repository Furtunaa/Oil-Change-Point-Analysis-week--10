"""Blueprint: /api/changepoint — Bayesian change-point analysis results."""
import numpy as np
from flask import Blueprint, jsonify
from dashboard.utils.data_loader import load_inference_data, load_price_df

changepoint_bp = Blueprint("changepoint", __name__, url_prefix="/api/changepoint")


@changepoint_bp.route("/summary", methods=["GET"])
def get_summary():
    """
    Return the switch-point summary:
    - MAP date and index
    - 94 % HDI bounds
    - Regime means (mu_1, mu_2) and percentage change
    """
    import arviz as az

    idata = load_inference_data()
    df = load_price_df()
    dates = df["Date"]

    # --- switch-point (tau) ---
    tau_samples = idata.posterior["tau"].values.flatten()
    map_index = int(np.bincount(tau_samples.astype(int)).argmax())

    hdi_tau = az.hdi(idata, var_names=["tau"], hdi_prob=0.94)
    low_idx = int(hdi_tau["tau"].values[0])
    high_idx = int(hdi_tau["tau"].values[1])

    # --- regime means ---
    mu1 = float(idata.posterior["mu_1"].values.flatten().mean())
    mu2 = float(idata.posterior["mu_2"].values.flatten().mean())

    hdi_all = az.hdi(idata, var_names=["mu_1", "mu_2"], hdi_prob=0.94)
    mu1_hdi = [float(hdi_all["mu_1"].values[0]), float(hdi_all["mu_1"].values[1])]
    mu2_hdi = [float(hdi_all["mu_2"].values[0]), float(hdi_all["mu_2"].values[1])]

    pct_change = float((mu2 - mu1) / abs(mu1) * 100)

    return jsonify({
        "switchpoint": {
            "map_index": map_index,
            "map_date": dates.iloc[map_index].isoformat(),
            "hdi_low_date": dates.iloc[low_idx].isoformat(),
            "hdi_high_date": dates.iloc[high_idx].isoformat(),
        },
        "regimes": {
            "mu_1_mean": mu1,
            "mu_2_mean": mu2,
            "mu_1_hdi": mu1_hdi,
            "mu_2_hdi": mu2_hdi,
            "pct_change": pct_change,
        },
    })


@changepoint_bp.route("/posterior/<variable>", methods=["GET"])
def get_posterior(variable):
    """
    Return raw posterior samples for a given variable (tau, mu_1, mu_2, sigma).
    """
    allowed = {"tau", "mu_1", "mu_2", "sigma"}
    if variable not in allowed:
        return jsonify({"error": f"Variable must be one of {sorted(allowed)}"}), 400

    idata = load_inference_data()
    samples = idata.posterior[variable].values.flatten().tolist()

    return jsonify({"variable": variable, "n_samples": len(samples), "samples": samples})
