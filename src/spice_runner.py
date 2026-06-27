"""
ngspice batch-mode runner.
Handles netlist templating, subprocess execution, and output file management.
"""

from pathlib import Path
import subprocess
import shutil
from typing import Optional

from src.config import SPICE_RESULTS_DIR, SPICE_NETLISTS_DIR
from src.model import HEMTParams
from src.config import SIM


def _make_netlist(params: HEMTParams, sweep_comment: str = "") -> str:
    """
    Build an ngspice netlist string for a GaN HEMT switching test.

    Uses a voltage-controlled current source (G-element) with a single-line
    VALUE expression for maximum compatibility across ngspice builds.

    The piecewise model is approximated using u() step functions:
        vov = V(gate) - Vth
        Ids = u(vov) * [u(vov-Vds)*Ids_lin + u(Vds-vov)*Ids_sat]
    """
    vth = params.vth
    k = params.k
    lam = params.lam

    vdd = SIM.vdd
    rload = SIM.r_load
    pulse_low = SIM.pulse_low
    pulse_high = SIM.pulse_high
    t_rise = SIM.t_rise
    t_fall = SIM.t_fall
    pulse_width = SIM.pulse_width
    pulse_period = SIM.pulse_period
    t_step = SIM.t_step
    t_stop = SIM.t_stop

    # Build single-line VALUE expression
    # vov = V(gate) - vth
    # lin_term = k*(2*vov*Vds - Vds^2)*(1+lam*Vds)
    # sat_term = k*vov^2*(1+lam*Vds)
    # Ids = max(0, u(vov)*(u(vov-Vds)*lin_term + u(Vds-vov)*sat_term))
    value_expr = (
        f"max(0, u(V(gate)-({vth}))"
        f"*(u((V(gate)-({vth}))-V(d_fet))"
        f"*({k})*(2*(V(gate)-({vth}))*V(d_fet)-V(d_fet)*V(d_fet))*(1+({lam})*V(d_fet))"
        f"+u(V(d_fet)-(V(gate)-({vth})))"
        f"*({k})*(V(gate)-({vth}))*(V(gate)-({vth}))*(1+({lam})*V(d_fet))))"
    )

    lines = [
        "* GaN HEMT Switching Test - behavioral model",
    ]
    if sweep_comment:
        lines.append(f"* {sweep_comment}")
    lines += [
        "*",
        f"Vdd  drain_node  0  DC {vdd}",
        f"Rload  drain_node  d_fet  {rload}",
        f"Gfet  d_fet  0  VALUE {{ {value_expr} }}",
        f"Vgate  gate  0  PULSE({pulse_low} {pulse_high} 0 {t_rise} {t_fall} {pulse_width} {pulse_period})",
        "*",
        f".tran {t_step} {t_stop}",
        ".save V(gate) V(d_fet) V(drain_node)",
        ".option rawfmt=ascii",
        ".end",
        "",
    ]
    return "\n".join(lines)


def check_ngspice() -> bool:
    """Return True if ngspice is available on PATH."""
    return shutil.which("ngspice") is not None


def write_netlist(params: HEMTParams, netlist_path: Optional[Path] = None) -> Path:
    """Write a populated ngspice netlist to disk. Returns the path."""
    if netlist_path is None:
        netlist_path = SPICE_NETLISTS_DIR / "gan_switch_test.cir"
    netlist_path.parent.mkdir(parents=True, exist_ok=True)
    netlist_path.write_text(_make_netlist(params))
    return netlist_path


def write_sweep_netlist(params: HEMTParams, label: str, netlist_path: Optional[Path] = None) -> Path:
    """Write a sweep variant netlist to disk."""
    if netlist_path is None:
        netlist_path = SPICE_NETLISTS_DIR / f"gan_switch_sweep_{label}.cir"
    netlist_path.parent.mkdir(parents=True, exist_ok=True)
    netlist_path.write_text(_make_netlist(params, sweep_comment=f"Sweep point: {label}"))
    return netlist_path


def run_ngspice(netlist_path: Path, output_path: Optional[Path] = None) -> Path:
    """
    Execute ngspice in batch mode on the given netlist.
    Returns path to the raw output file.
    Raises RuntimeError if ngspice is missing or simulation fails.
    """
    if not check_ngspice():
        raise RuntimeError(
            "ngspice not found on PATH. "
            "Install ngspice and add its bin directory to the system PATH."
        )

    SPICE_RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    if output_path is None:
        output_path = SPICE_RESULTS_DIR / f"{netlist_path.stem}.raw"

    cmd = ["ngspice", "-b", "-r", str(output_path), str(netlist_path)]

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=60,
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"ngspice failed (return code {result.returncode}).\n"
            f"stderr:\n{result.stderr}"
        )

    return output_path


def simulate(params: HEMTParams, label: str = "default") -> Path:
    """Write netlist and run ngspice. Returns path to output .raw file."""
    netlist_path = write_netlist(params, SPICE_NETLISTS_DIR / f"gan_switch_{label}.cir")
    return run_ngspice(netlist_path, SPICE_RESULTS_DIR / f"gan_switch_{label}.raw")
