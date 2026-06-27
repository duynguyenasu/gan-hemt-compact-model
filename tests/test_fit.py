"""
Tests for parameter fitting.
"""

import numpy as np
import pandas as pd
import pytest
from src.model import drain_current
from src.fit import fit_parameters, FitResult


def _make_synthetic_data(vth=-2.0, k=0.05, lam=0.02, noise=0.0) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    rows = []
    for vgs in [2.0, 2.5, 3.0, 3.5, 4.0]:
        for vds in np.linspace(0, 10, 40):
            ids = drain_current(np.array([vgs]), np.array([vds]), vth=vth, k=k, lam=lam)[0]
            ids += rng.normal(0, noise)
            rows.append({"vgs": vgs, "vds": vds, "ids": max(ids, 0)})
    return pd.DataFrame(rows)


def test_fit_returns_fit_result():
    df = _make_synthetic_data()
    result = fit_parameters(df)
    assert isinstance(result, FitResult)


def test_fit_accuracy_no_noise():
    """With clean data, fitted parameters should be very close to true values."""
    df = _make_synthetic_data(noise=0.0)
    result = fit_parameters(df)
    assert abs(result.params.vth - (-2.0)) < 0.01
    assert abs(result.params.k - 0.05) < 0.005
    assert abs(result.params.lam - 0.02) < 0.005


def test_fit_r2_high():
    """R² should be close to 1 for well-behaved synthetic data."""
    df = _make_synthetic_data(noise=1e-4)
    result = fit_parameters(df)
    assert result.r2 > 0.999, f"R² too low: {result.r2}"


def test_fit_rmse_finite():
    df = _make_synthetic_data()
    result = fit_parameters(df)
    assert np.isfinite(result.rmse)
    assert result.rmse >= 0
