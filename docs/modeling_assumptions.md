# Modeling Assumptions

This document lists the key simplifications made in this project and their implications.

---

## Device Model Assumptions

### 1. Square-Law Saturation
The model assumes `Ids ∝ Vov²` in saturation, which is a MOSFET-derived approximation. Real GaN HEMTs show a more linear `Ids ∝ Vov` relationship due to velocity saturation at high fields. This simplification overestimates current at high Vgs.

### 2. Constant Threshold Voltage
Vth is treated as a fixed parameter. In real devices, Vth shifts with temperature, drain bias (DIBL), and trap occupancy. These effects are not modeled here.

### 3. No Self-Heating
Power dissipation in the device heats the channel, which reduces mobility and shifts Vth. This project assumes isothermal operation.

### 4. No Gate Current
The model assumes the gate is perfectly insulating (Ig = 0). Real AlGaN/GaN HEMTs can exhibit gate leakage, especially at high temperatures or elevated gate bias.

### 5. No Trap Effects
GaN devices are known for current collapse and dynamic on-resistance caused by surface and buffer traps. These are entirely absent from this simplified model.

### 6. No Capacitances
The model is purely DC/quasi-static. Gate-source capacitance (Cgs), gate-drain capacitance (Cgd), and drain-source capacitance (Cds) are not included. This means the model cannot capture accurate switching speed.

---

## Data Assumptions

### Synthetic Dataset
The I–V data in `data/raw/sample_iv_data.csv` is generated from the same model equations with added Gaussian noise. This means:
- Parameter extraction will recover near-perfect parameters
- The fitting exercise validates the implementation, not a real device
- R² values will be unrealistically high (~0.9999)

For real research, this data should be replaced with measured wafer data or TCAD simulation output.

---

## SPICE Simulation Assumptions

### Behavioral Source Approximation
The GaN HEMT is represented by an E-element (behavioral voltage source) rather than a compiled compact model. This:
- Avoids the need for Verilog-A or compiled model infrastructure
- Runs in any standard ngspice installation
- May produce numerical artifacts at region boundaries (cutoff ↔ linear ↔ saturation)

### Series Resistance Model
The switching circuit uses a resistive load from VDD to drain. No parasitic inductances, bond wire resistance, or PCB parasitics are included.

---

## Summary Table

| Assumption | Impact | Future Fix |
|------------|--------|------------|
| Square-law saturation | Overestimates Ids at high Vgs | Use velocity-saturation model |
| No temperature | Incorrect at T ≠ 300K | Add Vth(T), μ(T) equations |
| No traps | No current collapse | Add dynamic trap model |
| No capacitances | Cannot predict switching speed | Add Cgs, Cgd, Cds |
| Synthetic data | Unrealistically good fit | Replace with measured data |
| Behavioral SPICE | May have convergence issues | Use Verilog-A model |
