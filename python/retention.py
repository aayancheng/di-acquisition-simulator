"""Kaplan-Meier-style retention curves by channel. Uses observed activity, not model fit."""
import pandas as pd
from typing import Dict, List
from python.constants import CHANNELS


def retention_curve_by_channel(
    acquisitions: pd.DataFrame,
    activity: pd.DataFrame,
    horizon: int = 36,
) -> Dict[str, List[float]]:
    """Return {channel: [retention_m0, retention_m1, ..., retention_m{horizon-1}]}.

    retention_m is the fraction of originally-acquired clients still active at month m.
    Month 0 is always 1.0 (everyone active on acquisition day).
    """
    merged = activity.merge(acquisitions[["client_id", "channel"]], on="client_id")
    curves: Dict[str, List[float]] = {}
    for ch in CHANNELS:
        ch_clients = acquisitions[acquisitions["channel"] == ch]["client_id"]
        n = len(ch_clients)
        if n == 0:
            curves[ch] = [0.0] * horizon
            continue
        ch_activity = merged[merged["channel"] == ch]
        # For each month_index, count active clients / total clients in channel
        retention = []
        for m in range(horizon):
            active_at_m = ch_activity[
                (ch_activity["month_index"] == m) & (ch_activity["active"])
            ]["client_id"].nunique()
            retention.append(active_at_m / n)
        curves[ch] = retention
    return curves
