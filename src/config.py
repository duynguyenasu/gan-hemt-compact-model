"""
Central configuration for GaN HEMT compact model project.
"""

from pathlib import Path
from dataclasses import dataclass, field
from typing import List

# Project root
ROOT_DIR = Path(__file__).parent.parent

# Data paths
DATA_RAW = ROOT_DIR / "data" / "raw"
DATA_PROCESSED = ROOT_DIR / "data" / "processed"
FIGURES_DIR = ROOT_DIR / "figures"
SPICE_DIR = ROOT_DIR / "spice"
SPICE_MODELS_DIR = SPICE_DIR / "models"
SPICE_NETLISTS_DIR = SPICE_DIR / "netlists"
SPICE_RESULTS_DIR = SPICE_DIR / "results"

# File paths
SAMPLE_IV_DATA = DATA_RAW / "sample_iv_data.csv"
FITTED_IV_DATA = DATA_PROCESSED / "fitted_iv_data.csv"
SIMULATION_SUMMARY = DATA_PROCESSED / "simulation_summary.csv"
GAN_MODEL_LIB = SPICE_MODELS_DIR / "gan_model.lib"
NETLIST_SWITCH_TEST = SPICE_NETLISTS_DIR / "gan_switch_test.cir"
NETLIST_SWEEP_TEMPLATE = SPICE_NETLISTS_DIR / "gan_switch_sweep_template.cir"


@dataclass
class ModelDefaults:
    """Default GaN HEMT model parameters."""
    vth: float = -2.0       # Threshold voltage (V)
    k: float = 0.05         # Transconductance factor (A/V²)
    lam: float = 0.02       # Channel length modulation (1/V)


@dataclass
class FitDefaults:
    """Default parameter fitting configuration."""
    p0: List[float] = field(default_factory=lambda: [-1.5, 0.04, 0.015])
    bounds_lower: List[float] = field(default_factory=lambda: [-5.0, 1e-4, 0.0])
    bounds_upper: List[float] = field(default_factory=lambda: [0.0, 1.0, 0.5])
    max_fev: int = 10000


@dataclass
class SimulationDefaults:
    """Default ngspice simulation parameters."""
    vdd: float = 10.0           # Supply voltage (V)
    r_load: float = 50.0        # Load resistance (Ohm)
    pulse_high: float = 3.0     # Gate pulse high voltage (V)
    pulse_low: float = -3.0     # Gate pulse low voltage (V)
    pulse_period: float = 1e-6  # Pulse period (s)
    pulse_width: float = 0.5e-6 # Pulse width (s)
    t_rise: float = 10e-9       # Rise time (s)
    t_fall: float = 10e-9       # Fall time (s)
    t_stop: float = 3e-6        # Simulation stop time (s)
    t_step: float = 1e-9        # Time step (s)


@dataclass
class SweepDefaults:
    """Default parameter sweep ranges."""
    vth_values: List[float] = field(default_factory=lambda: [-2.5, -2.0, -1.5, -1.0])
    k_values: List[float] = field(default_factory=lambda: [0.03, 0.05, 0.07, 0.10])
    lam_values: List[float] = field(default_factory=lambda: [0.01, 0.02, 0.05, 0.10])


MODEL = ModelDefaults()
FIT = FitDefaults()
SIM = SimulationDefaults()
SWEEP = SweepDefaults()
