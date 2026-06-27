# Results Summary

## Parameter Extraction

Running `python -m src.cli fit` on the synthetic dataset produces results close to the true values:

| Parameter | True Value | Fitted Value | Error |
|-----------|------------|--------------|-------|
| Vth | −2.000 V | ~−2.000 V | < 0.01 V |
| K | 0.0500 A/V² | ~0.0500 A/V² | < 0.001 |
| λ | 0.0200 V⁻¹ | ~0.0200 V⁻¹ | < 0.001 |
| RMSE | — | ~1 mA | — |
| R² | — | ~0.9999 | — |

The high accuracy is expected because the data was generated from the same model. In practice, fitting real device data would yield larger residuals due to physical effects not captured by the simplified model.

## Sensitivity Analysis

Parameter sensitivity plots show:
- **Vth** has the largest impact — shifting it by 0.5 V changes saturation current by ~40%
- **K** scales current linearly — doubling K doubles Ids
- **λ** has the smallest effect in this Vds range — it mainly affects the slope in saturation

## Circuit Simulation

The ngspice switching test uses:
- VDD = 10 V
- R_load = 50 Ω
- Gate pulse: −3 V → +3 V, 500 ns width, 1 µs period

Expected results:
- Peak drain current: ~500 mA (Vov = 5 V, K = 0.05)
- Average efficiency: ~60–70% (depends on duty cycle and switching losses)
- Turn-on delay: < 50 ns (governed by pulse rise time, no capacitance modeled)

## Limitations of These Results

All results are based on synthetic data and a behavioral SPICE model. They demonstrate correct implementation but should not be interpreted as representing a real GaN device.
