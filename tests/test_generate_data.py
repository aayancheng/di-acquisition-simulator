# tests/test_generate_data.py
import pandas as pd
from python.generate_data import generate_acquisitions, generate_activity
from python.constants import CHANNELS, SEGMENTS, RANDOM_SEED

def test_acquisitions_shape_and_columns():
    df = generate_acquisitions(n_clients=1000, seed=RANDOM_SEED)
    assert len(df) == 1000
    assert set(df.columns) == {"client_id", "channel", "segment", "acquisition_date", "cac"}
    assert set(df["channel"].unique()) <= set(CHANNELS)
    assert set(df["segment"].unique()) <= set(SEGMENTS)
    assert (df["cac"] > 0).all()

def test_acquisitions_deterministic():
    df1 = generate_acquisitions(n_clients=500, seed=42)
    df2 = generate_acquisitions(n_clients=500, seed=42)
    pd.testing.assert_frame_equal(df1, df2)

def test_activity_one_row_per_client_month():
    acq = generate_acquisitions(n_clients=100, seed=RANDOM_SEED)
    act = generate_activity(acq, horizon_months=12)
    # Each client appears at most horizon_months times (fewer if churned)
    assert act.groupby("client_id").size().max() <= 12
    assert set(act.columns) >= {"client_id", "month_index", "monthly_revenue", "active"}
    # Month 0 (acquisition month): everyone active, one row per client
    month0 = act[act["month_index"] == 0]
    assert len(month0) == len(acq)
    assert month0["active"].all()

def test_activity_deterministic():
    acq = generate_acquisitions(n_clients=100, seed=RANDOM_SEED)
    act1 = generate_activity(acq, horizon_months=12)
    act2 = generate_activity(acq, horizon_months=12)
    pd.testing.assert_frame_equal(act1, act2)

def test_branch_channel_has_lower_churn_than_paid_search():
    """The signal we deliberately embedded: branch is stickier."""
    acq = generate_acquisitions(n_clients=5000, seed=RANDOM_SEED)
    act = generate_activity(acq, horizon_months=12)
    # Of clients acquired via each channel, what % are still active at month 12?
    branch_ids = acq[acq["channel"] == "branch"]["client_id"]
    paid_ids = acq[acq["channel"] == "paid_search"]["client_id"]
    branch_retention = act[(act["client_id"].isin(branch_ids)) & (act["month_index"] == 11) & act["active"]].shape[0] / len(branch_ids)
    paid_retention = act[(act["client_id"].isin(paid_ids)) & (act["month_index"] == 11) & act["active"]].shape[0] / len(paid_ids)
    assert branch_retention > paid_retention + 0.20, f"branch {branch_retention:.2f} vs paid {paid_retention:.2f}"
