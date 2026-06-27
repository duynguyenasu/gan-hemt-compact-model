"""
Parser for ngspice simulation output.
Handles ngspice raw ASCII output and converts to pandas DataFrame.
"""

from pathlib import Path
import re

import numpy as np
import pandas as pd


def _parse_ascii_raw(text: str) -> pd.DataFrame:
    """
    Parse ngspice ASCII raw file format into a DataFrame.

    ngspice 46 format observed:
        Values:
        0               1.234e-10        <- index TAB time (on same line)
                -3.000e+00               <- v(gate)
                1.000e+01                <- v(d_fet)
                1.000e+01                <- v(drain_node)
        1               2.345e-10
                ...
    """
    lines = text.splitlines()

    # Parse variable names from header
    variables: list[str] = []
    data_start = 0
    in_vars = False

    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.lower().startswith("variables:"):
            in_vars = True
            continue
        if in_vars:
            if stripped.lower().startswith("values:") or stripped.lower().startswith("data:"):
                data_start = i + 1
                in_vars = False
                break
            parts = stripped.split()
            if len(parts) >= 2:
                variables.append(parts[1].lower())

    if not variables:
        raise ValueError("No variables found in ngspice raw file.")

    n_vars = len(variables)
    rows: list[list[float]] = []
    pending: list[float] = []

    for line in lines[data_start:]:
        stripped = line.strip()
        if not stripped:
            continue

        parts = re.split(r"\s+", stripped)

        # Detect index line: first token is an integer, possibly followed by time value
        # e.g. "0\t0.000000e+00" splits to ["0", "0.000000e+00"]
        # or just "0" alone
        try:
            int(parts[0])
            # First token is integer index — flush pending row if complete
            if len(pending) == n_vars:
                rows.append(pending)
            pending = []
            # Remaining tokens on this line are data values (starting with time)
            for p in parts[1:]:
                try:
                    pending.append(float(p))
                except ValueError:
                    pass
            continue
        except ValueError:
            pass

        # Regular data line — all tokens are values
        for p in parts:
            try:
                pending.append(float(p))
            except ValueError:
                pass

    # Flush last row
    if len(pending) == n_vars:
        rows.append(pending)

    if not rows:
        raise ValueError("No numeric data found in ngspice raw file.")

    arr = np.array(rows)
    df = pd.DataFrame(arr, columns=variables)
    return df


def parse_raw(raw_path: Path) -> pd.DataFrame:
    """
    Parse an ngspice .raw output file into a DataFrame.
    Returns a DataFrame with columns corresponding to saved signals.
    """
    if not raw_path.exists():
        raise FileNotFoundError(f"Raw file not found: {raw_path}")

    try:
        text = raw_path.read_text(encoding="utf-8", errors="ignore")
        if "variables:" in text.lower():
            return _parse_ascii_raw(text)
    except Exception as e:
        raise RuntimeError(
            f"Failed to parse ngspice output at {raw_path}.\n"
            f"Original error: {e}"
        )

    raise RuntimeError(
        f"Could not identify format of ngspice output: {raw_path}\n"
        "Ensure netlist contains: .option rawfmt=ascii"
    )


def parse_csv_output(csv_path: Path) -> pd.DataFrame:
    """
    Parse a CSV output file produced by ngspice print/wrdata commands.
    """
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV output not found: {csv_path}")

    df = pd.read_csv(csv_path, sep=r"\s+", engine="python", comment="*")
    df.columns = [c.lower().strip() for c in df.columns]
    return df
