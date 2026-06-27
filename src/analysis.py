"""
Power and efficiency analysis from ngspice transient simulation data.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

from src.config import SIM, SIMULATION_SUMMARY, DATA_PROCESSED


@dataclass
class PowerMetrics:
    """Summary metrics from a transient power analysis."""
    label: str
    avg_input_power: float      # W — average power delivered by VDD
    avg_output_power: float     # W — average power dissipated in load
    avg_device_power: float     # W — average power in the HEMT
    efficiency: float           # dimensionless — Pout / Pin
    peak_current: float         # A — peak drain current
    turn_on_delay: float        # s — proxy: time for current to reach 10% of peak


def compute_power(df: pd.DataFrame, vdd: float = SIM.vdd, r_load: float = SIM.r_load) -> pd.DataFrame:
    """
    Compute instantaneous power signals from simulation DataFrame.

    Expected columns (from ngspice): time, v(gate), v(d_fet), v(drain_node)

    Signal convention:
    - V(drain_node): supply rail voltage (≈ VDD)
    - V(d_fet): voltage at drain of FET (top of sense resistor)
    - I_load = (V(drain_node) - V(d_fet)) / R_load  [current through load]
    - I_device ≈ I_load (series circuit)
    - P_input = VDD * I_load
    - P_output = V(d_fet) * I_load  (power at drain node, delivered to FET side)
    - P_load = I_load² * R_load
    - P_device = P_input - P_load
    """
    df = df.copy()

    # Normalize column names
    df.columns = [c.lower().strip() for c in df.columns]

    v_supply = df.get("v(drain_node)", pd.Series(np.full(len(df), vdd)))
    v_drain = df.get("v(d_fet)", df.get("v(drain)", pd.Series(np.zeros(len(df)))))

    i_load = (v_supply - v_drain) / r_load

    df["i_load"] = i_load
    df["p_input"] = v_supply * i_load
    df["p_load"] = i_load ** 2 * r_load
    df["p_device"] = df["p_input"] - df["p_load"]
    df["p_device"] = df["p_device"].clip(lower=0)

    return df


def extract_metrics(df: pd.DataFrame, label: str = "default") -> PowerMetrics:
    """
    Extract summary power metrics from a DataFrame with power columns.
    Call compute_power() first.
    """
    time = df["time"].to_numpy() if "time" in df.columns else np.arange(len(df))
    i_load = df["i_load"].to_numpy()
    p_input = df["p_input"].to_numpy()
    p_load = df["p_load"].to_numpy()
    p_device = df["p_device"].to_numpy()

    avg_pin = float(np.trapezoid(p_input, time) / (time[-1] - time[0])) if time[-1] > time[0] else 0.0
    avg_pout = float(np.trapezoid(p_load, time) / (time[-1] - time[0])) if time[-1] > time[0] else 0.0
    avg_pdev = float(np.trapezoid(p_device, time) / (time[-1] - time[0])) if time[-1] > time[0] else 0.0
    efficiency = avg_pout / avg_pin if avg_pin > 1e-12 else 0.0
    peak_current = float(np.max(np.abs(i_load)))

    # Turn-on delay: first time current exceeds 10% of peak
    threshold = 0.1 * peak_current
    above = np.where(np.abs(i_load) >= threshold)[0]
    turn_on_delay = float(time[above[0]]) if len(above) > 0 else float(time[-1])

    return PowerMetrics(
        label=label,
        avg_input_power=avg_pin,
        avg_output_power=avg_pout,
        avg_device_power=avg_pdev,
        efficiency=efficiency,
        peak_current=peak_current,
        turn_on_delay=turn_on_delay,
    )


def save_summary(metrics_list: list[PowerMetrics], path: Path = SIMULATION_SUMMARY) -> None:
    """Save a list of PowerMetrics to a CSV summary file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [
        {
            "label": m.label,
            "avg_input_power_W": m.avg_input_power,
            "avg_output_power_W": m.avg_output_power,
            "avg_device_power_W": m.avg_device_power,
            "efficiency": m.efficiency,
            "peak_current_A": m.peak_current,
            "turn_on_delay_s": m.turn_on_delay,
        }
        for m in metrics_list
    ]
    pd.DataFrame(rows).to_csv(path, index=False)
    print(f"Simulation summary saved to {path}")
