"""
Tests for ngspice output parser.
"""

import pandas as pd
import pytest
from pathlib import Path
import tempfile

from src.parser import _parse_ascii_raw, parse_csv_output


SAMPLE_ASCII_RAW = """\
Title: GaN HEMT Test
Date: Wed Apr  8 2026
Plotname: Transient Analysis
Flags: real
No. Variables: 4
No. Points: 3
Variables:
 0 time time
 1 v(gate) voltage
 2 v(d_fet) voltage
 3 v(drain_node) voltage
Values:
0
 0.000000e+00  -3.000000e+00   0.000000e+00   1.000000e+01
1
 1.000000e-09  -3.000000e+00   1.000000e-04   1.000000e+01
2
 2.000000e-09   3.000000e+00   5.000000e+00   1.000000e+01
"""


def test_parse_ascii_raw_columns():
    df = _parse_ascii_raw(SAMPLE_ASCII_RAW)
    assert "time" in df.columns
    assert "v(gate)" in df.columns
    assert len(df) == 3


def test_parse_ascii_raw_values():
    df = _parse_ascii_raw(SAMPLE_ASCII_RAW)
    assert df["time"].iloc[0] == pytest.approx(0.0)
    assert df["v(drain_node)"].iloc[0] == pytest.approx(10.0)


def test_parse_csv_output():
    content = "time v_gate v_drain\n0.0 -3.0 10.0\n1e-9 3.0 5.0\n"
    with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
        f.write(content)
        tmp = Path(f.name)
    df = parse_csv_output(tmp)
    assert "time" in df.columns
    assert len(df) == 2
    tmp.unlink()
