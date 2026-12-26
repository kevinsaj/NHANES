"""Data validation, aggregation, and an illustrative unweighted logistic model."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import norm

BANDS = ["0-<20", "20-<40", "40-<60", "60-<80", "80-100"]


def _require_columns(frame: pd.DataFrame, fields: set[str], name: str) -> None:
    missing = sorted(fields - set(frame.columns))
    if missing:
        raise ValueError(f"{name}: missing required columns: {', '.join(missing)}")
    if frame.empty:
        raise ValueError(f"{name}: no rows")


def _numeric(series: pd.Series, name: str) -> pd.Series:
    converted = pd.to_numeric(series, errors="coerce")
    if not np.isfinite(converted).all():
        raise ValueError(f"{name}: values must be finite numeric values without missingness")
    return converted


def _ids(series: pd.Series, name: str) -> pd.Series:
    if series.isna().any():
        raise ValueError(f"{name}: missing participant ID")
    values = series.astype(str).str.strip()
    if (values == "").any():
        raise ValueError(f"{name}: blank participant ID")
    return values


def aggregate_energy(foods: pd.DataFrame) -> pd.DataFrame:
    """Aggregate already NOVA-classified food records to UPF energy percentages.

    NOVA 4 denotes ultra-processed food; all NOVA groups contribute to the
    denominator. Unknown groups and zero-total participants are rejected rather
    than silently excluded. This function does not assign NOVA groups.
    """
    _require_columns(foods, {"participant_id", "energy_kcal", "nova_group"}, "foods")
    df = foods[["participant_id", "energy_kcal", "nova_group"]].copy()
    df["participant_id"] = _ids(df["participant_id"], "foods")
    df["energy_kcal"] = _numeric(df["energy_kcal"], "energy_kcal")
    nova = _numeric(df["nova_group"], "nova_group")
    if (df["energy_kcal"] < 0).any():
        raise ValueError("energy_kcal: negative energy is invalid")
    if not nova.isin([1, 2, 3, 4]).all():
        raise ValueError("nova_group: expected preassigned NOVA groups 1, 2, 3, or 4")
    df["upf_kcal"] = df["energy_kcal"].where(nova == 4, 0.0)
    totals = df.groupby("participant_id", as_index=False).agg(
        total_kcal=("energy_kcal", "sum"), upf_kcal=("upf_kcal", "sum")
    )
    if (totals["total_kcal"] <= 0).any():
        raise ValueError("each participant must have positive total energy")
    totals["upf_percent"] = (100.0 * totals["upf_kcal"] / totals["total_kcal"]).clip(0, 100)
    return totals


def prepare_analysis(foods: pd.DataFrame, participants: pd.DataFrame) -> pd.DataFrame:
    """Join participants to energy totals, then derive exposure and outcome."""
    required = {"participant_id", "age_years", "hscrp_mg_l", "current_smoker", "inactive"}
    _require_columns(participants, required, "participants")
    df = participants[["participant_id", "age_years", "hscrp_mg_l", "current_smoker", "inactive"]].copy()
    df["participant_id"] = _ids(df["participant_id"], "participants")
    if df["participant_id"].duplicated().any():
        raise ValueError("participants: duplicate participant IDs")
    for col in required - {"participant_id"}:
        df[col] = _numeric(df[col], col)
    if not df["age_years"].between(0, 120).all() or (df["hscrp_mg_l"] < 0).any():
        raise ValueError("invalid age or negative hs-CRP")
    for col in ["current_smoker", "inactive"]:
        if not df[col].isin([0, 1]).all():
            raise ValueError(f"{col}: expected 0 or 1")
        df[col] = df[col].astype(int)
    energy = aggregate_energy(foods)
    if set(df.participant_id) != set(energy.participant_id):
        raise ValueError("participant IDs differ between files; resolve eligibility and linkage before analysis")
    df = df.merge(energy, on="participant_id", validate="one_to_one")
    # 100% belongs in the final interval, while exact intermediate cutpoints
    # belong to the higher interval.
    indices = np.minimum((df["upf_percent"] // 20).astype(int), 4)
    df["upf_band"] = [BANDS[i] for i in indices]
    df["elevated_hscrp"] = (df["hscrp_mg_l"] >= 3.0).astype(int)
    return df.sort_values("participant_id").reset_index(drop=True)


def summarize_groups(analysis: pd.DataFrame) -> pd.DataFrame:
    """Unweighted descriptive counts and sample proportions by UPF band."""
    rows = []
    for band in BANDS:
        subset = analysis[analysis.upf_band == band]
        rows.append({"upf_band": band, "n": len(subset),
                     "elevated_n": int(subset.elevated_hscrp.sum()),
                     "elevated_proportion": float(subset.elevated_hscrp.mean()) if len(subset) else np.nan})
    return pd.DataFrame(rows)


def adjusted_logistic(analysis: pd.DataFrame) -> pd.DataFrame:
    """Fit an unweighted illustrative logistic model using maximum likelihood.

    The lowest band is the reference; age is expressed per ten years. This
    returns odds ratios and model-based Wald intervals, not risk ratios or
    complex-survey estimates. Raises on absent outcome variation, rank
    deficiency, or non-convergence rather than returning unreliable results.
    """
    if analysis.elevated_hscrp.nunique() != 2:
        raise ValueError("logistic model requires both outcome classes")
    present = [b for b in BANDS if b in set(analysis.upf_band)]
    if BANDS[0] not in present or len(present) < 2:
        raise ValueError("logistic model requires the lowest exposure band and at least one other band")
    names = ["intercept", *[f"upf_band:{b}" for b in present[1:]],
             "age_per_10_years", "current_smoker", "inactive"]
    X = np.column_stack([np.ones(len(analysis)), *[(analysis.upf_band == b).astype(float) for b in present[1:]],
                         analysis.age_years.to_numpy(dtype=float) / 10,
                         analysis.current_smoker, analysis.inactive]).astype(float)
    y = analysis.elevated_hscrp.to_numpy(dtype=float)
    if np.linalg.matrix_rank(X) != X.shape[1]:
        raise ValueError("logistic design matrix is rank deficient")

    def nll(beta):
        eta = X @ beta
        return float(np.sum(np.logaddexp(0, eta) - y * eta))

    def gradient(beta):
        return X.T @ (expit(X @ beta) - y)

    def hessian(beta):
        p = expit(X @ beta)
        return X.T @ (X * (p * (1 - p))[:, None])

    fit = minimize(nll, np.zeros(X.shape[1]), method="trust-exact", jac=gradient,
                   hess=hessian, options={"gtol": 1e-7, "maxiter": 200})
    if not np.isfinite(fit.x).all() or np.linalg.norm(gradient(fit.x), np.inf) > 1e-4:
        raise ValueError(f"logistic model did not converge: {fit.message}")
    info = hessian(fit.x)
    if np.linalg.cond(info) > 1e10 or np.max(np.abs(fit.x)) > 20:
        raise ValueError("logistic fit is unstable; inspect separation or sparse cells")
    se = np.sqrt(np.diag(np.linalg.inv(info)))
    z = norm.ppf(0.975)
    return pd.DataFrame({"term": names, "log_odds": fit.x,
                         "standard_error": se, "odds_ratio": np.exp(fit.x),
                         "ci95_lower": np.exp(fit.x - z * se), "ci95_upper": np.exp(fit.x + z * se),
                         "p_value": 2 * norm.sf(np.abs(fit.x / se))})
