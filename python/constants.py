"""Single source of truth for tunable parameters. Mirror in app/client/src/lib/constants.js."""
from typing import Final

CHANNELS: Final = ["paid_search", "referral", "branch", "affiliate", "organic"]
SEGMENTS: Final = ["mass", "mass_affluent", "self_directed_active", "HNW"]

LTV_HORIZON_MONTHS: Final = 36
ANNUAL_DISCOUNT_RATE: Final = 0.10
MONTHLY_DISCOUNT_RATE: Final = ANNUAL_DISCOUNT_RATE / 12

VERDICT_SCALE_MIN: Final = 3.0
VERDICT_HOLD_MIN: Final = 1.5

# Synthetic-data parameters (channel-level signal embedded here)
CHANNEL_PROFILES: Final = {
    "paid_search":  {"base_cac": 280, "monthly_churn": 0.085, "segment_mix": {"mass": 0.55, "mass_affluent": 0.30, "self_directed_active": 0.12, "HNW": 0.03}},
    "referral":     {"base_cac": 95,  "monthly_churn": 0.025, "segment_mix": {"mass": 0.20, "mass_affluent": 0.35, "self_directed_active": 0.30, "HNW": 0.15}},
    "branch":       {"base_cac": 520, "monthly_churn": 0.018, "segment_mix": {"mass": 0.10, "mass_affluent": 0.25, "self_directed_active": 0.25, "HNW": 0.40}},
    "affiliate":    {"base_cac": 210, "monthly_churn": 0.060, "segment_mix": {"mass": 0.45, "mass_affluent": 0.35, "self_directed_active": 0.15, "HNW": 0.05}},
    "organic":      {"base_cac": 35,  "monthly_churn": 0.045, "segment_mix": {"mass": 0.40, "mass_affluent": 0.35, "self_directed_active": 0.20, "HNW": 0.05}},
}

# Avg monthly fee revenue per client by segment, before churn
SEGMENT_MONTHLY_REVENUE: Final = {
    "mass":                  12.0,
    "mass_affluent":         42.0,
    "self_directed_active":  85.0,
    "HNW":                   210.0,
}

DEFAULT_ANNUAL_BUDGET: Final = 5_000_000
DEFAULT_ALLOCATION: Final = {
    "paid_search": 0.40, "referral": 0.15, "branch": 0.25, "affiliate": 0.10, "organic": 0.10,
}

RANDOM_SEED: Final = 42
