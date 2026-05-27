# tests/test_retention.py
import pytest
import pandas as pd
from python.generate_data import generate_acquisitions, generate_activity
from python.retention import retention_curve_by_channel
from python.constants import LTV_HORIZON_MONTHS, CHANNELS

def test_retention_curve_shape():
    acq = generate_acquisitions(n_clients=2000, seed=42)
    act = generate_activity(acq, horizon_months=LTV_HORIZON_MONTHS)
    curves = retention_curve_by_channel(acq, act, horizon=LTV_HORIZON_MONTHS)
    assert set(curves.keys()) == set(CHANNELS)
    for ch, curve in curves.items():
        assert len(curve) == LTV_HORIZON_MONTHS
        assert curve[0] == 1.0  # everyone active at month 0
        # monotone non-increasing
        for i in range(1, len(curve)):
            assert curve[i] <= curve[i-1], f"{ch} not monotone at month {i}"
        assert 0.0 <= curve[-1] <= 1.0

def test_branch_curve_above_paid_search_curve():
    acq = generate_acquisitions(n_clients=5000, seed=42)
    act = generate_activity(acq, horizon_months=LTV_HORIZON_MONTHS)
    curves = retention_curve_by_channel(acq, act, horizon=LTV_HORIZON_MONTHS)
    # Branch should be above paid_search at every month after the first few
    for m in range(6, LTV_HORIZON_MONTHS):
        assert curves["branch"][m] > curves["paid_search"][m]

def test_horizon_mismatch_raises():
    acq = generate_acquisitions(n_clients=100, seed=42)
    act = generate_activity(acq, horizon_months=12)  # only 12 months of data
    with pytest.raises(ValueError, match="horizon"):
        retention_curve_by_channel(acq, act, horizon=36)  # requesting 36
