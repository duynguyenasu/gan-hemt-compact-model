# Theory Background

## GaN HEMT Device Physics

A GaN High Electron Mobility Transistor (HEMT) is a field-effect transistor that exploits the two-dimensional electron gas (2DEG) formed at the AlGaN/GaN heterojunction interface.

### Two-Dimensional Electron Gas (2DEG)

The spontaneous and piezoelectric polarization difference between AlGaN and GaN creates a sheet charge at their interface without intentional doping. This 2DEG provides:
- Very high electron mobility (~2000 cm²/V·s)
- High sheet charge density (~10¹³ cm⁻²)
- Excellent high-frequency performance

### Depletion-Mode Operation

Most AlGaN/GaN HEMTs are naturally depletion-mode (normally-on) devices — the 2DEG exists without gate bias. A negative gate voltage depletes the channel, turning the device off. The threshold voltage Vth is therefore negative (typically −1 V to −5 V).

---

## Compact Modeling

A compact model is a computationally efficient, physics-inspired mathematical description of a transistor suitable for circuit simulation. Unlike TCAD simulations (which solve full physical equations on a mesh), compact models use analytical equations with a small set of parameters.

### Piecewise Model Used in This Project

This project uses the simplest physically meaningful model — a MOSFET-like square-law model adapted for GaN:

**Overdrive voltage:**
```
Vov = Vgs - Vth
```

**Three operating regions:**

| Region | Condition | Ids |
|--------|-----------|-----|
| Cutoff | Vov ≤ 0 | 0 |
| Linear | Vds < Vov | K(2·Vov·Vds − Vds²)(1 + λ·Vds) |
| Saturation | Vds ≥ Vov | K·Vov²·(1 + λ·Vds) |

**Channel length modulation (λ):**
In real devices, the depletion region at the drain extends slightly as Vds increases, effectively shortening the channel and causing a slight increase in saturation current. This is captured by the `(1 + λ·Vds)` term.

---

## Parameter Extraction

Parameter extraction fits the model to measured (or synthetic) I–V data using nonlinear least squares:

```
minimize  Σ [ Ids_measured(i) − Ids_model(Vgs_i, Vds_i; Vth, K, λ) ]²
```

This is solved using `scipy.optimize.curve_fit`, which implements the Levenberg–Marquardt algorithm — a standard method for nonlinear regression.

---

## SPICE Simulation

SPICE (Simulation Program with Integrated Circuit Emphasis) is the industry-standard tool for circuit-level simulation. This project uses ngspice (open-source SPICE) to simulate a simple switching circuit containing the GaN device.

The behavioral element approach used here approximates the transistor using a voltage-controlled current source (E-element), which implements the drain current equations directly in SPICE syntax — avoiding the need for a full compiled compact model.

---

## References

- Pearton, S.J., Abernathy, C.R., Ren, F. (2006). *Gallium Nitride Processing for Electronics, Sensors and Spintronics*. Springer.
- Tsividis, Y. (2010). *Operation and Modeling of the MOS Transistor* (3rd ed.). Oxford University Press.
- ngspice documentation: https://ngspice.sourceforge.io/docs.html
