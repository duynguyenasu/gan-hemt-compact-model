"""
GaN HEMT simplified piecewise drain current model.
"""

from dataclasses import dataclass
import numpy as np
from numpy.typing import ArrayLike


@dataclass
class HEMTParams:
    """GaN HEMT model parameters."""
    vth: float = -2.0    # Threshold voltage (V)
    k: float = 0.05      # Transconductance factor (A/V²)
    lam: float = 0.02    # Channel length modulation (1/V)

    def __post_init__(self) -> None:
        if self.k <= 0:
            raise ValueError(f"k must be positive, got {self.k}")
        if self.lam < 0:
            raise ValueError(f"lam must be non-negative, got {self.lam}")


def classify_regions(
    vgs: np.ndarray, vds: np.ndarray, vth: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Classify operating regions for each (Vgs, Vds) pair.

    Returns boolean masks: (cutoff, linear, saturation)
    """
    vov = vgs - vth
    cutoff = vov <= 0
    linear = (~cutoff) & (vds < vov)
    saturation = (~cutoff) & (vds >= vov)
    return cutoff, linear, saturation


def drain_current(
    vgs: ArrayLike,
    vds: ArrayLike,
    vth: float = -2.0,
    k: float = 0.05,
    lam: float = 0.02,
) -> np.ndarray:
    """
    Compute GaN HEMT drain current using a piecewise analytical model.

    Regions:
    - Cutoff:     Vgs < Vth  →  Ids = 0
    - Linear:     Vds < Vov  →  Ids = K * (2*Vov*Vds - Vds²) * (1 + λ*Vds)
    - Saturation: Vds ≥ Vov  →  Ids = K * Vov² * (1 + λ*Vds)

    where Vov = Vgs - Vth

    Parameters
    ----------
    vgs : array-like — Gate-source voltage (V)
    vds : array-like — Drain-source voltage (V)
    vth : float      — Threshold voltage (V)
    k   : float      — Transconductance factor (A/V²)
    lam : float      — Channel length modulation (1/V)

    Returns
    -------
    ids : np.ndarray — Drain current (A), non-negative
    """
    vgs = np.atleast_1d(np.asarray(vgs, dtype=float))
    vds = np.atleast_1d(np.asarray(vds, dtype=float))

    if vgs.shape != vds.shape:
        raise ValueError(
            f"vgs and vds must have the same shape, got {vgs.shape} and {vds.shape}"
        )

    vov = vgs - vth
    ids = np.zeros_like(vds)

    _, linear, saturation = classify_regions(vgs, vds, vth)

    ids[linear] = (
        k * (2 * vov[linear] * vds[linear] - vds[linear] ** 2)
        * (1 + lam * vds[linear])
    )
    ids[saturation] = k * vov[saturation] ** 2 * (1 + lam * vds[saturation])

    return np.maximum(ids, 0.0)


def drain_current_from_params(
    vgs: ArrayLike, vds: ArrayLike, params: HEMTParams
) -> np.ndarray:
    """Convenience wrapper accepting a HEMTParams dataclass."""
    return drain_current(vgs, vds, vth=params.vth, k=params.k, lam=params.lam)
