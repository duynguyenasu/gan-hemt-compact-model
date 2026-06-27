"""
Tests for power and efficiency analysis.
"""

import numpy as np
import pandas as pd
import pytest
from src.analysis import compute_power, extract_metrics


def _make_sim_df() -> pd.DataFrame:
    """Synthetic transient DataFrame simulating a switching event."""
    t = np.linspace(0, 3e-6, 300)
    v_gate = np.where(t > 0.5e-6, 3.0, -3.0)
    v_drain_node = np.full_like(t, 10.0)
    # Simple: current flows when gate is high
    i_load = np.where(t > 0.5e-6, 0.1, 0.0)  # 100 mA when on
    v_d_fet = v_drain_node - i_load * 50.0    # V = VDD - I*Rload

    return pd.DataFrame({
        "time": t,
        "v(gate)": v_gate,
        "v(drain_node)": v_drain_node,
        "v(d_fet)": v_d_fet,
    })


def test_compute_power_columns():
    df = compute_power(_make_sim_df())
    assert "i_load" in df.columns
    assert "p_input" in df.columns
    assert "p_load" in df.columns
    assert "p_device" in df.columns


def test_power_non_negative():
    df = compute_power(_make_sim_df())
    assert np.all(df["p_load"] >= 0)
    assert np.all(df["p_device"] >= 0)


def test_metrics_finite():
    df = compute_power(_make_sim_df())
    m = extract_metrics(df, label="test")
    assert np.isfinite(m.avg_input_power)
    assert np.isfinite(m.efficiency)
    assert np.isfinite(m.peak_current)


def test_efficiency_between_0_and_1():
    df = compute_power(_make_sim_df())
    m = extract_metrics(df)
    assert 0.0 <= m.efficiency <= 1.0
