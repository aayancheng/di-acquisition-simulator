"""Synthetic data generator. Channel-level signal is embedded via CHANNEL_PROFILES."""
import numpy as np
import pandas as pd
from python.constants import (
    CHANNELS, SEGMENTS, CHANNEL_PROFILES, SEGMENT_MONTHLY_REVENUE, RANDOM_SEED
)


def generate_acquisitions(n_clients: int = 5000, seed: int = RANDOM_SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    # Channel allocation: roughly proportional to inverse CAC (cheaper channels acquire more)
    weights = np.array([1 / CHANNEL_PROFILES[c]["base_cac"] for c in CHANNELS])
    weights = weights / weights.sum()
    channels = rng.choice(CHANNELS, size=n_clients, p=weights)

    segments = []
    cacs = []
    for ch in channels:
        prof = CHANNEL_PROFILES[ch]
        # Use explicit ordering to align with SEGMENTS list
        seg_probs = [prof["segment_mix"][s] for s in SEGMENTS]
        seg = rng.choice(SEGMENTS, p=seg_probs)
        segments.append(seg)
        # CAC: log-normal around base, modest noise
        cacs.append(rng.lognormal(mean=np.log(prof["base_cac"]), sigma=0.15))

    # Acquisition dates spread across 24 months ending ~now
    start = pd.Timestamp("2024-01-01")
    months_offset = rng.integers(0, 24, size=n_clients)
    acquisition_dates = [start + pd.DateOffset(months=int(m)) for m in months_offset]

    df = pd.DataFrame({
        "client_id": [f"C{i:06d}" for i in range(n_clients)],
        "channel": channels,
        "segment": segments,
        "acquisition_date": acquisition_dates,
        "cac": np.round(cacs, 2),
    })
    return df.sort_values("client_id").reset_index(drop=True)


def generate_activity(
    acquisitions: pd.DataFrame,
    horizon_months: int = 36,
    seed: int = RANDOM_SEED + 1,
) -> pd.DataFrame:
    """For each client, simulate monthly active/churn + revenue until churn or horizon."""
    rng = np.random.default_rng(seed)
    rows = []
    for _, row in acquisitions.iterrows():
        churn_p = CHANNEL_PROFILES[row["channel"]]["monthly_churn"]
        # Segment adjusts churn: HNW churns less, mass churns more
        seg_mult = {"mass": 1.3, "mass_affluent": 1.0, "self_directed_active": 0.9, "HNW": 0.6}
        p = min(0.99, churn_p * seg_mult[row["segment"]])
        base_rev = SEGMENT_MONTHLY_REVENUE[row["segment"]]
        for m in range(horizon_months):
            if m == 0:
                active = True
            else:
                # Survive prior month?
                survived = rng.random() > p  # consume RNG unconditionally
                active = survived
            if not active and m > 0:
                rows.append({"client_id": row["client_id"], "month_index": m,
                             "monthly_revenue": 0.0, "active": False})
                break
            rev = base_rev * rng.lognormal(mean=0, sigma=0.10) if active else 0.0
            rows.append({"client_id": row["client_id"], "month_index": m,
                         "monthly_revenue": round(rev, 2), "active": active})
    return pd.DataFrame(rows)


def main():
    acq = generate_acquisitions()
    act = generate_activity(acq)
    acq.to_csv("data/raw/acquisitions.csv", index=False)
    act.to_csv("data/raw/client_activity.csv", index=False)
    print(f"Wrote {len(acq)} acquisitions, {len(act)} activity rows")


if __name__ == "__main__":
    main()
