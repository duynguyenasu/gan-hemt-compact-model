"""
Parameter extraction for GaN HEMT compact model.
Fits Vth, K, Lambda from I-V data using nonlinear least squares.
"""

from pathlib import Path
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

from src.model import drain_current, HEMTParams
from src.config import SAMPLE_IV_DATA, FITTED_IV_DATA, FIT, DATA_PROCESSED


@dataclass
class FitResult:
    """Results from parameter extraction."""
    params: HEMTParams
    rmse: float
    mae: float
    r2: float


def load_iv_data(path: Path = SAMPLE_IV_DATA) -> pd.DataFrame:
    """
    Load I-V data from CSV.

    Expected columns: vgs, vds, ids
    """
    if not path.exists():
        raise FileNotFoundError(f"I-V data not found at {path}")
    df = pd.read_csv(path)
    required = {"vgs", "vds", "ids"}
    if not required.issubset(df.columns):
        raise ValueError(f"CSV must contain columns: {required}, got: {set(df.columns)}")
    return df


def _model_flat(X: tuple, vth: float, k: float, lam: float) -> np.ndarray:
    """Flat model function for use with scipy curve_fit."""
    vgs, vds = X
    return drain_current(vgs, vds, vth=vth, k=k, lam=lam)


def fit_parameters(df: pd.DataFrame) -> FitResult:
    """
    Fit model parameters from a DataFrame with columns vgs, vds, ids.

    Returns a FitResult with fitted HEMTParams and error metrics.
    """
    vgs = df["vgs"].to_numpy()
    vds = df["vds"].to_numpy()
    ids = df["ids"].to_numpy()

    popt, _ = curve_fit(
        _model_flat,
        (vgs, vds),
        ids,
        p0=FIT.p0,
        bounds=(FIT.bounds_lower, FIT.bounds_upper),
        maxfev=FIT.max_fev,
    )

    vth_fit, k_fit, lam_fit = popt
    params = HEMTParams(vth=vth_fit, k=k_fit, lam=lam_fit)

    ids_pred = drain_current(vgs, vds, vth=vth_fit, k=k_fit, lam=lam_fit)
    residuals = ids - ids_pred
    rmse = float(np.sqrt(np.mean(residuals ** 2)))
    mae = float(np.mean(np.abs(residuals)))
    ss_res = np.sum(residuals ** 2)
    ss_tot = np.sum((ids - ids.mean()) ** 2)
    r2 = float(1 - ss_res / ss_tot) if ss_tot > 0 else 0.0

    return FitResult(params=params, rmse=rmse, mae=mae, r2=r2)


def save_fitted_data(df: pd.DataFrame, params: HEMTParams, path: Path = FITTED_IV_DATA) -> None:
    """Save original data with predicted values to CSV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    df = df.copy()
    df["ids_predicted"] = drain_current(
        df["vgs"].to_numpy(), df["vds"].to_numpy(),
        vth=params.vth, k=params.k, lam=params.lam
    )
    df["residual"] = df["ids"] - df["ids_predicted"]
    df.to_csv(path, index=False)
    print(f"Fitted data saved to {path}")


def run_fit(data_path: Path = SAMPLE_IV_DATA, save: bool = True) -> FitResult:
    """Load data, fit parameters, optionally save results."""
    df = load_iv_data(data_path)
    result = fit_parameters(df)
    if save:
        save_fitted_data(df, result.params)
    return result
