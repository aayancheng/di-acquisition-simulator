# tests/test_ltv.py
import math
from python.ltv import discounted_ltv

def test_discounted_ltv_no_churn_no_discount():
    # Flat $100/mo revenue, retention=1.0 for 12 months, discount=0 → $1200
    retention = [1.0] * 12
    ltv = discounted_ltv(monthly_revenue=100.0, retention=retention, monthly_discount=0.0)
    assert math.isclose(ltv, 1200.0, rel_tol=1e-6)

def test_discounted_ltv_with_churn():
    # 50% retention each month, no discount: $100 * (1 + 0.5 + 0.25 + ...) → 200
    retention = [0.5 ** i for i in range(60)]
    ltv = discounted_ltv(monthly_revenue=100.0, retention=retention, monthly_discount=0.0)
    assert math.isclose(ltv, 200.0, rel_tol=1e-6)

def test_discount_reduces_ltv():
    retention = [1.0] * 36
    no_disc = discounted_ltv(100.0, retention, monthly_discount=0.0)
    with_disc = discounted_ltv(100.0, retention, monthly_discount=0.10/12)
    assert with_disc < no_disc
