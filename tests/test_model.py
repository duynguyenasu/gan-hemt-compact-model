"""
Tests for GaN HEMT device model.
"""

import numpy as np
import pytest
from src.model import drain_current, HEMTParams, classify_regions


def test_cutoff_region():
    """Current must be zero below threshold."""
    vgs = np.array([-3.0, -2.5, -2.0])
    vds = np.array([5.0, 5.0, 5.0])
    ids = drain_current(vgs, vds, vth=-2.0)
    assert np.all(ids == 0.0), "Expected zero current in cutoff region"


def test_saturation_increases_with_vgs():
    """Higher Vgs should produce higher saturation current."""
    vds = np.array([10.0, 10.0, 10.0])
    vgs = np.array([0.0, 1.0, 2.0])
    ids = drain_current(vgs, vds, vth=-2.0)
    assert ids[0] < ids[1] < ids[2], "Saturation current should increase with Vgs"


def test_linear_region_zero_at_zero_vds():
    """Current must be zero when Vds = 0."""
    vgs = np.array([1.0, 2.0, 3.0])
    vds = np.zeros(3)
    ids = drain_current(vgs, vds, vth=-2.0)
    np.testing.assert_allclose(ids, 0.0, atol=1e-12)


def test_non_negative_output():
    """Current must never be negative."""
    rng = np.random.default_rng(0)
    vgs = rng.uniform(-4, 4, 500)
    vds = rng.uniform(0, 12, 500)
    ids = drain_current(vgs, vds)
    assert np.all(ids >= 0), "Drain current must be non-negative"


def test_channel_length_modulation():
    """Lambda > 0 should produce slight current increase in saturation."""
    vgs = np.array([2.0, 2.0])
    vds = np.array([5.0, 10.0])
    ids = drain_current(vgs, vds, vth=-2.0, k=0.05, lam=0.02)
    assert ids[1] > ids[0], "Lambda should cause current to increase with Vds in saturation"


def test_shape_mismatch_raises():
    """Mismatched input shapes should raise ValueError."""
    with pytest.raises(ValueError):
        drain_current(np.array([1.0, 2.0]), np.array([1.0]))


def test_hemt_params_invalid_k():
    """HEMTParams should reject non-positive K."""
    with pytest.raises(ValueError):
        HEMTParams(k=-0.1)


def test_classify_regions():
    """Region classification should be mutually exclusive and exhaustive."""
    vgs = np.array([-3.0, 0.5, 0.5])
    vds = np.array([5.0, 0.5, 5.0])
    cutoff, linear, saturation = classify_regions(vgs, vds, vth=-2.0)
    assert cutoff[0] and not linear[0] and not saturation[0]
    assert not cutoff[1] and linear[1] and not saturation[1]
    assert not cutoff[2] and not linear[2] and saturation[2]
