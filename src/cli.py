"""
Command-line interface for GaN HEMT compact model project.

Usage:
    python -m src.cli fit
    python -m src.cli plot-fit
    python -m src.cli run-spice
    python -m src.cli analyze-power
    python -m src.cli sweep --param Vth --values -2.5 -2.0 -1.5
    python -m src.cli all
"""

import argparse
import sys
from pathlib import Path


def cmd_fit(args: argparse.Namespace) -> int:
    from src.fit import run_fit
    print("=== Parameter Fitting ===")
    result = run_fit(save=True)
    p = result.params
    print(f"  Vth    = {p.vth:.4f} V")
    print(f"  K      = {p.k:.6f} A/V²")
    print(f"  Lambda = {p.lam:.6f} 1/V")
    print(f"  RMSE   = {result.rmse * 1000:.4f} mA")
    print(f"  MAE    = {result.mae * 1000:.4f} mA")
    print(f"  R²     = {result.r2:.6f}")
    return 0


def cmd_plot_fit(args: argparse.Namespace) -> int:
    from src.fit import run_fit, load_iv_data
    from src.plots import plot_iv_curves, plot_residuals, plot_sensitivity, plot_transfer_summary
    from src.config import FITTED_IV_DATA
    import pandas as pd

    print("=== Generating Fit Plots ===")
    result = run_fit(save=True)

    df_raw = load_iv_data()
    plot_iv_curves(df_raw, params=result.params)
    print("  ✓ iv_curves.png")

    plot_transfer_summary(df_raw, params=result.params)
    print("  ✓ transfer_summary.png")

    if FITTED_IV_DATA.exists():
        df_fit = pd.read_csv(FITTED_IV_DATA)
        plot_residuals(df_fit)
        print("  ✓ residuals.png")

    plot_sensitivity(result.params)
    print("  ✓ sensitivity.png")
    return 0


def cmd_run_spice(args: argparse.Namespace) -> int:
    from src.fit import run_fit
    from src.spice_runner import simulate, check_ngspice

    if not check_ngspice():
        print("ERROR: ngspice not found on PATH. Install ngspice first.")
        return 1

    print("=== Running ngspice Simulation ===")
    result = run_fit(save=False)
    try:
        output = simulate(result.params, label="default")
        print(f"  ✓ Simulation complete: {output}")
    except RuntimeError as e:
        print(f"  ERROR: {e}")
        return 1
    return 0


def cmd_analyze_power(args: argparse.Namespace) -> int:
    from src.config import SPICE_RESULTS_DIR
    from src.parser import parse_raw
    from src.analysis import compute_power, extract_metrics, save_summary
    from src.plots import plot_transient, plot_instantaneous_power, plot_efficiency_across_simulations, plot_sensitivity_sweep_metrics

    raw_files = list(SPICE_RESULTS_DIR.glob("*.raw"))
    if not raw_files:
        print("No simulation results found. Run 'run-spice' first.")
        return 1

    print("=== Power Analysis ===")
    metrics_list = []
    for raw_file in raw_files:
        try:
            df = parse_raw(raw_file)
            df = compute_power(df)
            label = raw_file.stem.replace("gan_switch_", "")
            m = extract_metrics(df, label=label)
            metrics_list.append(m)
            print(f"  {m.label}:")
            print(f"    Avg input power  = {m.avg_input_power * 1000:.2f} mW")
            print(f"    Avg output power = {m.avg_output_power * 1000:.2f} mW")
            print(f"    Efficiency       = {m.efficiency * 100:.1f}%")
            print(f"    Peak current     = {m.peak_current * 1000:.2f} mA")
            plot_transient(df, label=label)
            print(f"  ✓ transient_{label}.png")
            plot_instantaneous_power(df, label=label)
            print(f"  ✓ power_{label}.png")
        except Exception as e:
            print(f"  WARNING: Could not parse {raw_file.name}: {e}")

    if metrics_list:
        save_summary(metrics_list)
        plot_efficiency_across_simulations()
        print("  ✓ efficiency_across_simulations.png")
        plot_sensitivity_sweep_metrics()
        print("  ✓ sensitivity_sweep_metrics.png")
    return 0


def cmd_sweep(args: argparse.Namespace) -> int:
    from src.fit import run_fit
    from src.spice_runner import simulate, check_ngspice
    from src.parser import parse_raw
    from src.analysis import compute_power, extract_metrics, save_summary
    from src.plots import plot_sweep_summary
    from src.model import HEMTParams
    from src.config import DATA_PROCESSED
    import pandas as pd

    if not check_ngspice():
        print("ERROR: ngspice not found on PATH.")
        return 1

    param = args.param.lower()
    values = [float(v) for v in args.values]

    if param not in ("vth", "k", "lambda", "lam"):
        print(f"ERROR: --param must be one of: Vth, K, Lambda")
        return 1

    print(f"=== Sweeping {args.param} over {values} ===")
    base_result = run_fit(save=False)
    base = base_result.params

    metrics_list = []
    for val in values:
        if param == "vth":
            p = HEMTParams(vth=val, k=base.k, lam=base.lam)
            label = f"Vth={val:.2f}"
        elif param == "k":
            p = HEMTParams(vth=base.vth, k=val, lam=base.lam)
            label = f"K={val:.4f}"
        else:
            p = HEMTParams(vth=base.vth, k=base.k, lam=val)
            label = f"lam={val:.3f}"

        try:
            raw_path = simulate(p, label=label.replace("=", "_"))
            df = parse_raw(raw_path)
            df = compute_power(df)
            m = extract_metrics(df, label=label)
            metrics_list.append(m)
            print(f"  ✓ {label} — efficiency={m.efficiency*100:.1f}%, peak={m.peak_current*1000:.1f} mA")
        except Exception as e:
            print(f"  WARNING: {label} failed: {e}")

    if metrics_list:
        save_summary(metrics_list, DATA_PROCESSED / f"sweep_{param}.csv")
        summary_df = pd.DataFrame([
            {"label": m.label, "efficiency": m.efficiency, "peak_current_A": m.peak_current}
            for m in metrics_list
        ])
        plot_sweep_summary(summary_df, args.param)
    return 0


def cmd_all(args: argparse.Namespace) -> int:
    print("\n" + "=" * 50)
    print("  GaN HEMT Full Pipeline")
    print("=" * 50 + "\n")

    steps = [
        ("Fit", cmd_fit),
        ("Plot Fit", cmd_plot_fit),
        ("Run SPICE", cmd_run_spice),
        ("Analyze Power", cmd_analyze_power),
    ]
    for name, fn in steps:
        print(f"\n--- {name} ---")
        rc = fn(args)
        if rc != 0:
            print(f"  Step '{name}' failed, continuing...")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(
        description="GaN HEMT Compact Model CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("fit", help="Fit model parameters from I-V data")
    subparsers.add_parser("plot-fit", help="Generate fitting plots")
    subparsers.add_parser("run-spice", help="Run ngspice transient simulation")
    subparsers.add_parser("analyze-power", help="Analyze power from simulation results")
    subparsers.add_parser("all", help="Run full pipeline")

    sweep_p = subparsers.add_parser("sweep", help="Sweep a model parameter")
    sweep_p.add_argument("--param", required=True, choices=["Vth", "K", "Lambda"], help="Parameter to sweep")
    sweep_p.add_argument("--values", nargs="+", required=True, help="Values to sweep over")

    args = parser.parse_args()

    handlers = {
        "fit": cmd_fit,
        "plot-fit": cmd_plot_fit,
        "run-spice": cmd_run_spice,
        "analyze-power": cmd_analyze_power,
        "sweep": cmd_sweep,
        "all": cmd_all,
    }

    sys.exit(handlers[args.command](args))


if __name__ == "__main__":
    main()
