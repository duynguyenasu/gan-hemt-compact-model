# GaN HEMT Compact Model

> A full device-to-circuit workflow for GaN transistor modeling, parameter extraction, and circuit-level simulation.

---

## Abstract

This project implements a simplified compact model for Gallium Nitride High Electron Mobility Transistors (GaN HEMTs), covering the full undergraduate-to-early-research workflow: analytical device modeling, parameter extraction from I–V data, transient circuit simulation via ngspice, and power/efficiency analysis. All tooling is open-source, local, and reproducible.

---

## Why GaN?

GaN HEMTs are the transistors of choice for next-generation power electronics and RF systems. Compared to silicon, GaN offers:

- **Higher breakdown voltage** — enabling high-voltage power conversion
- **Faster switching** — critical for RF and high-frequency power supplies
- **Lower on-resistance** — reducing conduction losses
- **High-temperature operation** — suitable for harsh environments (automotive, aerospace)

Applications include EV inverters, 5G base stations, satellite power systems, and military radar.

---

## What is a Device-to-Circuit Workflow?

A device-to-circuit workflow connects physics-based transistor modeling to circuit-level performance prediction:

```
I–V Data  →  Compact Model  →  Parameter Extraction  →  SPICE Netlist  →  Circuit Simulation  →  Power/Efficiency Analysis
```

This is the standard flow used in industrial IC design and academic research for evaluating new semiconductor technologies.

---

## Project Structure

```
gan-hemt-compact-model/
├── data/
│   ├── raw/              — Input I–V data (synthetic)
│   └── processed/        — Fitted data, simulation summaries
├── docs/                 — Theory, assumptions, results
├── figures/              — All output plots
├── notebooks/            — Jupyter walkthroughs
├── spice/
│   ├── models/           — SPICE model library (.lib)
│   ├── netlists/         — Circuit netlists (.cir)
│   └── results/          — ngspice output files
├── src/
│   ├── config.py         — Centralized paths and defaults
│   ├── model.py          — Piecewise drain current model
│   ├── data_gen.py       — Synthetic I–V data generator
│   ├── fit.py            — Nonlinear least-squares fitting
│   ├── spice_runner.py   — ngspice subprocess wrapper
│   ├── parser.py         — ngspice output parser
│   ├── analysis.py       — Power and efficiency analysis
│   ├── plots.py          — All visualization functions
│   ├── cli.py            — Command-line interface
│   └── utils.py          — Shared utilities
├── tests/                — pytest test suite
├── requirements.txt
└── pyproject.toml
```

---

## Mathematical Model

The drain current is described by a piecewise analytical model:

**Cutoff region** (Vgs < Vth):
```
Ids = 0
```

**Linear (triode) region** (Vds < Vgs − Vth):
```
Ids = K · (2·Vov·Vds − Vds²) · (1 + λ·Vds)
```

**Saturation region** (Vds ≥ Vgs − Vth):
```
Ids = K · Vov² · (1 + λ·Vds)
```

where `Vov = Vgs − Vth` is the overdrive voltage.

| Parameter | Symbol | Description              | Default  |
|-----------|--------|--------------------------|----------|
| Threshold voltage | Vth | Gate voltage to turn on device | −2.0 V |
| Transconductance factor | K | Controls current magnitude | 0.05 A/V² |
| Channel length modulation | λ | Slope of Ids in saturation | 0.02 V⁻¹ |

---

## Pipeline Diagram

```
[sample_iv_data.csv]
        │
        ▼
[fit.py] — nonlinear least squares
        │
        ▼
[HEMTParams: Vth, K, λ]
        │
        ├──► [plots.py] → iv_curves.png, sensitivity.png, residuals.png
        │
        └──► [spice_runner.py] → gan_switch_test.cir
                    │
                    ▼
              [ngspice -b]
                    │
                    ▼
              [parser.py] → DataFrame
                    │
                    ▼
              [analysis.py] → PowerMetrics
                    │
                    ▼
              [plots.py] → transient.png, sweep_*.png
```

---

## Installation

```bash
# Clone or unzip the project
cd gan-hemt-compact-model

# Install dependencies
pip install -r requirements.txt

# Install ngspice (Windows)
# Download from: https://ngspice.sourceforge.io/download.html
# Add ngspice/bin to system PATH

# Generate sample data
python -m src.data_gen
```

---

## Usage

```bash
# Fit model parameters from I–V data
python -m src.cli fit

# Generate fitting plots (I–V curves, residuals, sensitivity)
python -m src.cli plot-fit

# Run ngspice transient simulation
python -m src.cli run-spice

# Analyze power and efficiency
python -m src.cli analyze-power

# Sweep a parameter
python -m src.cli sweep --param Vth --values -2.5 -2.0 -1.5 -1.0
python -m src.cli sweep --param K --values 0.03 0.05 0.07 0.10
python -m src.cli sweep --param Lambda --values 0.01 0.02 0.05

# Run full pipeline
python -m src.cli all

# Run tests
pytest tests/ -v
```

---

## Expected Outputs

After running `python -m src.cli all`:

```
figures/
├── iv_curves.png       — Measured vs fitted I–V characteristics
├── residuals.png       — Fitting residuals by Vgs
├── sensitivity.png     — Parameter sensitivity (Vth, K, λ)
├── transient.png       — Switching waveforms from ngspice
└── sweep_vth.png       — Efficiency and peak current vs Vth

data/processed/
├── fitted_iv_data.csv      — Original data + predictions + residuals
└── simulation_summary.csv  — Power metrics per simulation run
```

---

## Sensitivity Analysis

The sensitivity analysis sweeps each parameter ±50% around its fitted value while holding others fixed. This identifies which parameters most strongly influence device behavior — a standard step before circuit-level optimization.

---

## Power and Efficiency Analysis

From the ngspice transient simulation of a switching circuit:

- **P_input** = VDD × I_load (instantaneous)
- **P_load** = I_load² × R_load (useful output power)
- **P_device** = P_input − P_load (dissipated in transistor)
- **Efficiency** = avg(P_load) / avg(P_input)
- **Turn-on delay** = time for current to reach 10% of peak

---

## Limitations

- **Simplified model** — no self-heating, trap effects, or gate current
- **Synthetic data** — parameters are illustrative, not from real device measurements
- **Behavioral SPICE** — uses E-source approximation, not a physics-based compact model
- **No capacitance** — transient behavior is purely resistive

---

## Suggested Future Work

1. **Temperature dependence** — model Vth(T) and K(T) with Arrhenius-style equations
2. **Verilog-A / OpenVAF export** — generate a proper compact model for industry simulators
3. **Real TCAD data** — replace synthetic data with Sentaurus or Atlas simulation output
4. **AI-assisted fitting** — use neural networks or Gaussian processes for parameter extraction
5. **GaN vs Silicon comparison** — benchmark against Si MOSFET compact model under same conditions

---

## Author

**Le Duc Duy Nguyen**
B.S. Electrical Engineering, Arizona State University
