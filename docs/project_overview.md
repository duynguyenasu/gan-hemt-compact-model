# Project Overview

## Motivation

GaN HEMT devices are central to modern power electronics research. Understanding how to model, characterize, and simulate them is a core skill for anyone working in semiconductor device engineering or power IC design.

This project was built as a self-directed research portfolio piece to demonstrate:
- Understanding of transistor compact modeling
- Practical implementation of parameter extraction
- Integration of Python with industry-standard circuit simulators
- Professional code organization and documentation

## Architecture

The project is organized into five functional layers:

**Layer 1 — Device Model** (`src/model.py`)
Implements the piecewise drain current equations as a vectorized Python function.

**Layer 2 — Data and Fitting** (`src/data_gen.py`, `src/fit.py`)
Generates synthetic I–V data and extracts model parameters via nonlinear least squares.

**Layer 3 — Circuit Simulation** (`src/spice_runner.py`, `src/parser.py`)
Writes SPICE netlists, runs ngspice in batch mode, and parses output back into Python.

**Layer 4 — Analysis** (`src/analysis.py`)
Computes instantaneous power, average metrics, and efficiency from simulation data.

**Layer 5 — Interface** (`src/cli.py`, `src/plots.py`)
Provides a command-line interface and generates all plots.

## Target Audience

This project is written at the level of an advanced undergraduate or early-stage graduate student in electrical engineering. No prior SPICE experience is required.
