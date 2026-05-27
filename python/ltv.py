"""Discounted LTV: sum over months of (retention_m * revenue_m) / (1 + r)^m."""
from typing import List

def discounted_ltv(monthly_revenue: float, retention: List[float], monthly_discount: float) -> float:
    """Compute the net present value of future revenue from a cohort.

    Args:
        monthly_revenue: Blended monthly revenue per active client.
        retention: List of retention fractions [r_0, r_1, ...] where r_m is the
                   fraction of originally-acquired clients still active at month m.
        monthly_discount: Monthly discount rate (e.g., 0.10/12 for 10% annual).

    Returns:
        Discounted LTV per originally-acquired client.
    """
    total = 0.0
    for m, r in enumerate(retention):
        total += (monthly_revenue * r) / ((1.0 + monthly_discount) ** m)
    return total
