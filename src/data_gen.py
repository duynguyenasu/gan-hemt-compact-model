"""
Generate sample_iv_data.csv for the GaN HEMT project.
Run this script once to populate data/raw/sample_iv_data.csv.
"""

from pathlib import Path
import numpy as np
import pandas as pd

# True parameters (educational synthetic dataset)
VTH_TRUE = -2.0
K_TRUE = 0.05
LAM_TRUE = 0.02
NOISE_STD = 0.0005  # A — small noise to make fitting nontrivial

VGS_VALUES = [2.0, 2.5, 3.0, 3.5, 4.0]  # V
VDS_POINTS = 60  # points per curve


def gan_ids(vgs, vds, vth, k, lam):
    vov = vgs - vth
    if vov <= 0:
        return 0.0
    if vds < vov:
        return k * (2 * vov * vds - vds**2) * (1 + lam * vds)
    else:
        return k * vov**2 * (1 + lam * vds)


def generate(save_path: Path) -> None:
    rng = np.random.default_rng(42)
    rows = []
    for vgs in VGS_VALUES:
        vds_arr = np.linspace(0.0, 10.0, VDS_POINTS)
        for vds in vds_arr:
            ids_clean = gan_ids(vgs, vds, VTH_TRUE, K_TRUE, LAM_TRUE)
            noise = rng.normal(0, NOISE_STD)
            ids = max(ids_clean + noise, 0.0)
            rows.append({"vgs": round(vgs, 2), "vds": round(vds, 4), "ids": ids})

    df = pd.DataFrame(rows)
    save_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(save_path, index=False)
    print(f"Saved {len(df)} rows to {save_path}")


if __name__ == "__main__":
    from src.config import SAMPLE_IV_DATA
    generate(SAMPLE_IV_DATA)
