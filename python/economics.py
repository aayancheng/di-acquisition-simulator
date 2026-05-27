"""Per-channel CAC, LTV, payback, LTV:CAC, verdict, retention curve, cumulative revenue."""
import pandas as pd
from typing import Dict
from python.constants import (
    CHANNELS, SEGMENTS, LTV_HORIZON_MONTHS, MONTHLY_DISCOUNT_RATE,
    VERDICT_SCALE_MIN, VERDICT_HOLD_MIN, SEGMENT_MONTHLY_REVENUE,
)
from python.retention import retention_curve_by_channel
from python.ltv import discounted_ltv


def verdict_for(ltv_cac: float) -> str:
    """Return SCALE / HOLD / CUT based on LTV:CAC ratio."""
    if ltv_cac >= VERDICT_SCALE_MIN:
        return "SCALE"
    if ltv_cac >= VERDICT_HOLD_MIN:
        return "HOLD"
    return "CUT"


def compute_channel_economics(
    acquisitions: pd.DataFrame,
    activity: pd.DataFrame,
) -> Dict[str, dict]:
    """Compute per-channel economics using cohort retention and discounted LTV.

    Returns a dict keyed by channel ID, each value containing:
      cac, ltv, ltv_cac, payback_months, verdict,
      retention_curve, cumulative_revenue, segment_mix, blended_monthly_revenue
    """
    curves = retention_curve_by_channel(acquisitions, activity, horizon=LTV_HORIZON_MONTHS)
    out: Dict[str, dict] = {}
    for ch in CHANNELS:
        ch_acq = acquisitions[acquisitions["channel"] == ch]
        cac = float(ch_acq["cac"].mean())
        # Segment mix from observed acquisitions
        seg_mix = (ch_acq["segment"].value_counts(normalize=True)
                   .reindex(SEGMENTS).fillna(0.0).to_dict())
        # Blended monthly revenue per active client (weighted by observed segment mix)
        blended_rev = sum(seg_mix[s] * SEGMENT_MONTHLY_REVENUE[s] for s in SEGMENTS)
        retention = curves[ch]
        ltv = discounted_ltv(blended_rev, retention, MONTHLY_DISCOUNT_RATE)
        ltv_cac = ltv / cac if cac > 0 else 0.0
        # Cumulative undiscounted revenue per acquired client (for payback period)
        # Month 0 revenue is included in payback calc (begin-of-period convention:
        # a client pays fees in their acquisition month). Consistent with discounted_ltv.
        cumulative = []
        running = 0.0
        for m, r in enumerate(retention):
            running += blended_rev * r
            cumulative.append(round(running, 2))
        # Payback = first month where cumulative revenue >= CAC (1-indexed for readability)
        payback = next(
            (m + 1 for m, c in enumerate(cumulative) if c >= cac),
            LTV_HORIZON_MONTHS + 1  # sentinel: not recovered within horizon
        )
        out[ch] = {
            "cac": round(cac, 2),
            "ltv": round(ltv, 2),
            "ltv_cac": round(ltv_cac, 3),
            "payback_months": payback,
            "verdict": verdict_for(ltv_cac),
            "retention_curve": [round(x, 4) for x in retention],
            "cumulative_revenue": cumulative,
            "segment_mix": {k: round(v, 4) for k, v in seg_mix.items()},
            "blended_monthly_revenue": round(blended_rev, 2),
        }
    return out
