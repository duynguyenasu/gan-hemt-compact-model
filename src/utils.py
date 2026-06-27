"""
Shared utilities for the GaN HEMT project.
"""

from pathlib import Path
import numpy as np


def ensure_dirs(*paths: Path) -> None:
    """Create directories if they do not exist."""
    for p in paths:
        p.mkdir(parents=True, exist_ok=True)


def linspace_vds(v_start: float = 0.0, v_stop: float = 10.0, n: int = 200) -> np.ndarray:
    """Return a standard Vds sweep array."""
    return np.linspace(v_start, v_stop, n)


def format_si(value: float, unit: str, decimals: int = 4) -> str:
    """Format a value with SI prefix for display."""
    abs_val = abs(value)
    if abs_val >= 1:
        return f"{value:.{decimals}f} {unit}"
    elif abs_val >= 1e-3:
        return f"{value * 1e3:.{decimals}f} m{unit}"
    elif abs_val >= 1e-6:
        return f"{value * 1e6:.{decimals}f} µ{unit}"
    else:
        return f"{value * 1e9:.{decimals}f} n{unit}"
