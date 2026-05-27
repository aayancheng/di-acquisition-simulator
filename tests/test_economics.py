from python.economics import compute_channel_economics, verdict_for

def test_verdict_buckets():
    assert verdict_for(ltv_cac=4.0) == "SCALE"
    assert verdict_for(ltv_cac=2.0) == "HOLD"
    assert verdict_for(ltv_cac=1.0) == "CUT"
    assert verdict_for(ltv_cac=3.0) == "SCALE"   # boundary inclusive
    assert verdict_for(ltv_cac=1.5) == "HOLD"    # boundary inclusive

def test_channel_economics_has_required_fields():
    from python.generate_data import generate_acquisitions, generate_activity
    acq = generate_acquisitions(n_clients=2000, seed=42)
    act = generate_activity(acq, horizon_months=36)
    econ = compute_channel_economics(acq, act)
    for ch, e in econ.items():
        assert set(e.keys()) >= {
            "cac", "ltv", "ltv_cac", "payback_months", "verdict",
            "retention_curve", "segment_mix", "cumulative_revenue"
        }
        assert e["cac"] > 0
        assert e["ltv"] > 0
        assert e["verdict"] in {"SCALE", "HOLD", "CUT"}
        assert len(e["retention_curve"]) == 36
        assert len(e["cumulative_revenue"]) == 36

def test_branch_has_higher_ltv_than_paid_search():
    """Story we want to surface in the demo: branch is expensive but sticky."""
    from python.generate_data import generate_acquisitions, generate_activity
    acq = generate_acquisitions(n_clients=5000, seed=42)
    act = generate_activity(acq, horizon_months=36)
    econ = compute_channel_economics(acq, act)
    assert econ["branch"]["ltv"] > econ["paid_search"]["ltv"]
    assert econ["branch"]["ltv_cac"] > econ["paid_search"]["ltv_cac"], (
        f"branch ltv_cac={econ['branch']['ltv_cac']} should exceed "
        f"paid_search ltv_cac={econ['paid_search']['ltv_cac']}"
    )
