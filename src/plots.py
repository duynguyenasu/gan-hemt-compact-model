"""
Visualization for GaN HEMT compact model project.
All plots save to figures/ directory.
"""

from pathlib import Path
from typing import Optional

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.model import drain_current, HEMTParams
from src.config import FIGURES_DIR, DATA_PROCESSED
from src.utils import linspace_vds, ensure_dirs


def _save(fig: plt.Figure, name: str, save_path: Optional[Path]) -> None:
    path = save_path or (FIGURES_DIR / name)
    ensure_dirs(path.parent)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {path}")


def plot_iv_curves(
    df: pd.DataFrame,
    params: Optional[HEMTParams] = None,
    save_path: Optional[Path] = None,
) -> None:
    """Plot measured vs fitted I-V curves grouped by Vgs."""
    vgs_vals = sorted(df["vgs"].unique())
    colors = plt.cm.plasma(np.linspace(0.1, 0.9, len(vgs_vals)))

    fig, ax = plt.subplots(figsize=(9, 6))
    for vgs, color in zip(vgs_vals, colors):
        subset = df[df["vgs"] == vgs].sort_values("vds")
        ax.plot(subset["vds"], subset["ids"], "o", markersize=4,
                color=color, alpha=0.6, label=f"Measured Vgs={vgs:.1f} V")
        if params is not None:
            vds_fine = linspace_vds(0, subset["vds"].max())
            ids_fit = drain_current(np.full_like(vds_fine, vgs), vds_fine,
                                    vth=params.vth, k=params.k, lam=params.lam)
            ax.plot(vds_fine, ids_fit, "-", lw=2, color=color,
                    label=f"Model Vgs={vgs:.1f} V")

    ax.set_xlabel("Vds (V)", fontsize=13)
    ax.set_ylabel("Ids (A)", fontsize=13)
    ax.set_title("Measured vs Predicted GaN HEMT I-V Curves", fontsize=14, fontweight="bold")
    ax.legend(fontsize=8, loc="upper left", ncol=2)
    ax.grid(True, alpha=0.3)
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)
    plt.tight_layout()
    _save(fig, "iv_curves.png", save_path)


def plot_transfer_summary(
    df: pd.DataFrame,
    params: Optional[HEMTParams] = None,
    save_path: Optional[Path] = None,
) -> None:
    """
    Transfer-style summary: Ids at highest Vds vs Vgs.
    Shows measured vs predicted at saturation.
    """
    vds_max = df["vds"].max()
    subset = df[df["vds"] == vds_max].sort_values("vgs")

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(subset["vgs"], subset["ids"], "o-", lw=2, ms=6,
            color="steelblue", label="Measured at highest Vds")

    if params is not None:
        vgs_fine = np.linspace(subset["vgs"].min(), subset["vgs"].max(), 100)
        ids_pred = drain_current(vgs_fine, np.full_like(vgs_fine, vds_max),
                                 vth=params.vth, k=params.k, lam=params.lam)
        ax.plot(vgs_fine, ids_pred, "--s", lw=2, ms=6,
                color="darkorange", label="Predicted at highest Vds",
                markevery=20)

    ax.set_xlabel("Vgs (V)", fontsize=13)
    ax.set_ylabel("Ids (A)", fontsize=13)
    ax.set_title("Transfer-Style Summary", fontsize=14, fontweight="bold")
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    _save(fig, "transfer_summary.png", save_path)


def plot_residuals(df: pd.DataFrame, save_path: Optional[Path] = None) -> None:
    """Plot residuals (ids - ids_predicted) vs Vds with colorbar by Vgs."""
    if "residual" not in df.columns:
        raise ValueError("DataFrame must contain 'residual' column.")

    fig, ax = plt.subplots(figsize=(9, 5))
    vgs_vals = sorted(df["vgs"].unique())
    norm = plt.Normalize(vmin=min(vgs_vals), vmax=max(vgs_vals))
    cmap = plt.cm.viridis

    for vgs in vgs_vals:
        subset = df[df["vgs"] == vgs].sort_values("vds")
        color = cmap(norm(vgs))
        ax.scatter(subset["vds"], subset["residual"], color=color, s=40, alpha=0.8)

    sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
    sm.set_array([])
    fig.colorbar(sm, ax=ax, label="Vgs (V)")
    ax.axhline(0, color="black", linewidth=1, linestyle="--")
    ax.set_xlabel("Vds (V)", fontsize=13)
    ax.set_ylabel("Residual (A)", fontsize=13)
    ax.set_title("Fit Residuals", fontsize=14, fontweight="bold")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    _save(fig, "residuals.png", save_path)


def plot_sensitivity(params: HEMTParams, save_path: Optional[Path] = None) -> None:
    """Plot sensitivity of Ids to variations in Vth, K, and Lambda."""
    vds = linspace_vds()
    vgs_fixed = 1.0

    fig, axes = plt.subplots(1, 3, figsize=(14, 5))

    ax = axes[0]
    for delta in [-0.5, -0.25, 0.0, 0.25, 0.5]:
        vth_test = params.vth + delta
        ids = drain_current(np.full_like(vds, vgs_fixed), vds,
                            vth=vth_test, k=params.k, lam=params.lam)
        ls = "-" if delta == 0 else "--"
        ax.plot(vds, ids * 1000, ls, lw=2, label=f"Vth = {vth_test:.2f} V")
    ax.set_title("Vth Sensitivity", fontweight="bold")
    ax.set_xlabel("Vds (V)")
    ax.set_ylabel("Ids (mA)")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)

    ax = axes[1]
    for scale in [0.5, 0.75, 1.0, 1.25, 1.5]:
        k_test = params.k * scale
        ids = drain_current(np.full_like(vds, vgs_fixed), vds,
                            vth=params.vth, k=k_test, lam=params.lam)
        ls = "-" if scale == 1.0 else "--"
        ax.plot(vds, ids * 1000, ls, lw=2, label=f"K = {k_test:.4f}")
    ax.set_title("Transconductance (K) Sensitivity", fontweight="bold")
    ax.set_xlabel("Vds (V)")
    ax.set_ylabel("Ids (mA)")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)

    ax = axes[2]
    for scale in [0.0, 0.5, 1.0, 2.0, 4.0]:
        lam_test = params.lam * scale
        ids = drain_current(np.full_like(vds, vgs_fixed), vds,
                            vth=params.vth, k=params.k, lam=lam_test)
        ls = "-" if scale == 1.0 else "--"
        ax.plot(vds, ids * 1000, ls, lw=2, label=f"λ = {lam_test:.3f}")
    ax.set_title("Channel Modulation (λ) Sensitivity", fontweight="bold")
    ax.set_xlabel("Vds (V)")
    ax.set_ylabel("Ids (mA)")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)

    plt.suptitle("Parameter Sensitivity Analysis", fontsize=14, fontweight="bold")
    plt.tight_layout()
    _save(fig, "sensitivity.png", save_path)


def plot_transient(df: pd.DataFrame, label: str = "baseline",
                   save_path: Optional[Path] = None) -> None:
    """
    Plot transient switching waveforms: gate voltage, drain voltage, drain current.
    df must have: time, v(gate), v(d_fet), v(drain_node), i_load
    """
    time_ns = df["time"] * 1e9  # convert to ns

    fig, axes = plt.subplots(3, 1, figsize=(10, 9), sharex=True)

    # Gate voltage
    v_gate = df.get("v(gate)", pd.Series(np.zeros(len(df))))
    axes[0].plot(time_ns, v_gate, color="steelblue", lw=1.5)
    axes[0].set_ylabel("Gate (V)", fontsize=11)
    axes[0].grid(True, alpha=0.3)

    # Drain voltage
    v_drain = df.get("v(d_fet)", pd.Series(np.zeros(len(df))))
    axes[1].plot(time_ns, v_drain, color="darkorange", lw=1.5)
    axes[1].set_ylabel("Drain (V)", fontsize=11)
    axes[1].grid(True, alpha=0.3)

    # Drain current
    axes[2].plot(time_ns, df["i_load"], color="seagreen", lw=1.5)
    axes[2].set_ylabel("Ids (A)", fontsize=11)
    axes[2].set_xlabel("Time (ns)", fontsize=11)
    axes[2].grid(True, alpha=0.3)

    plt.suptitle(f"Transient Switching Waveforms: {label}", fontsize=14, fontweight="bold")
    plt.tight_layout()
    _save(fig, f"transient_{label}.png", save_path)


def plot_instantaneous_power(df: pd.DataFrame, label: str = "baseline",
                              save_path: Optional[Path] = None) -> None:
    """
    Plot instantaneous device, input, and output power vs time.
    df must have: time, p_input, p_load, p_device, i_load
    """
    time_ns = df["time"] * 1e9

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(time_ns, df["p_device"], color="steelblue", lw=1.5, label="Device power")
    ax.plot(time_ns, df["p_input"], color="darkorange", lw=1.5, label="Input power")
    ax.plot(time_ns, df["p_load"], color="seagreen", lw=1.5, label="Output power")

    ax.set_xlabel("Time (ns)", fontsize=12)
    ax.set_ylabel("Power (W)", fontsize=12)
    ax.set_title(f"Instantaneous Power: {label}", fontsize=14, fontweight="bold")
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    _save(fig, f"power_{label}.png", save_path)


def plot_efficiency_across_simulations(save_path: Optional[Path] = None) -> None:
    """
    Plot efficiency across all sweep simulations by loading all sweep CSVs.
    """
    sweep_files = list(DATA_PROCESSED.glob("sweep_*.csv"))
    if not sweep_files:
        print("No sweep CSV files found. Run sweep commands first.")
        return

    all_rows = []
    for f in sweep_files:
        df = pd.read_csv(f)
        all_rows.append(df)

    combined = pd.concat(all_rows, ignore_index=True)

    fig, ax = plt.subplots(figsize=(14, 5))
    x = range(len(combined))
    ax.bar(x, combined["efficiency"], color="mediumpurple", alpha=0.85)
    ax.set_xticks(list(x))
    ax.set_xticklabels(combined["label"], rotation=45, ha="right", fontsize=8)
    ax.set_ylabel("Efficiency", fontsize=12)
    ax.set_title("Efficiency Across Simulations", fontsize=14, fontweight="bold")
    ax.grid(True, alpha=0.3, axis="y")
    ax.set_ylim(0, 1.05)
    plt.tight_layout()
    _save(fig, "efficiency_across_simulations.png", save_path)


def plot_sensitivity_sweep_metrics(save_path: Optional[Path] = None) -> None:
    """
    Plot peak current and efficiency vs swept parameter value for Vth, K, Lambda.
    """
    param_map = {
        "vth": DATA_PROCESSED / "sweep_vth.csv",
        "k": DATA_PROCESSED / "sweep_k.csv",
        "lambda": DATA_PROCESSED / "sweep_lambda.csv",
    }

    available = {k: v for k, v in param_map.items() if v.exists()}
    if not available:
        print("No sweep CSVs found.")
        return

    fig, axes = plt.subplots(2, 1, figsize=(10, 8))
    colors = {"vth": "seagreen", "k": "steelblue", "lambda": "darkorange"}

    for param, csv_path in available.items():
        df = pd.read_csv(csv_path)
        # Extract numeric swept value from label
        values = []
        for lbl in df["label"]:
            try:
                val = float(lbl.split("=")[-1])
                values.append(val)
            except Exception:
                values.append(float("nan"))
        df["swept_value"] = values
        df = df.dropna(subset=["swept_value"])
        color = colors.get(param, "gray")

        axes[0].plot(df["swept_value"], df["peak_current_A"],
                     "o-", lw=2, ms=6, color=color, label=param)
        axes[1].plot(df["swept_value"], df["efficiency"],
                     "s--", lw=2, ms=6, color=color, label=param)

    axes[0].set_ylabel("Peak current (A)", fontsize=11)
    axes[0].legend(fontsize=10)
    axes[0].grid(True, alpha=0.3)

    axes[1].set_ylabel("Efficiency", fontsize=11)
    axes[1].set_xlabel("Swept parameter value", fontsize=11)
    axes[1].legend(fontsize=10)
    axes[1].grid(True, alpha=0.3)

    plt.suptitle("Sensitivity Sweep Metrics", fontsize=14, fontweight="bold")
    plt.tight_layout()
    _save(fig, "sensitivity_sweep_metrics.png", save_path)


def plot_sweep_summary(summary_df: pd.DataFrame, param_name: str,
                       save_path: Optional[Path] = None) -> None:
    """Plot efficiency and peak current across a parameter sweep."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    labels = summary_df["label"].tolist()
    x = range(len(labels))

    axes[0].bar(x, summary_df["efficiency"] * 100, color="steelblue", alpha=0.8)
    axes[0].set_xticks(list(x))
    axes[0].set_xticklabels(labels, rotation=30, ha="right")
    axes[0].set_ylabel("Efficiency (%)", fontsize=11)
    axes[0].set_title(f"Efficiency vs {param_name}", fontweight="bold")
    axes[0].grid(True, alpha=0.3, axis="y")

    axes[1].bar(x, summary_df["peak_current_A"] * 1000, color="darkorange", alpha=0.8)
    axes[1].set_xticks(list(x))
    axes[1].set_xticklabels(labels, rotation=30, ha="right")
    axes[1].set_ylabel("Peak Current (mA)", fontsize=11)
    axes[1].set_title(f"Peak Current vs {param_name}", fontweight="bold")
    axes[1].grid(True, alpha=0.3, axis="y")

    plt.suptitle(f"Sweep Analysis: {param_name}", fontsize=14, fontweight="bold")
    plt.tight_layout()
    _save(fig, f"sweep_{param_name.lower()}.png", save_path)
