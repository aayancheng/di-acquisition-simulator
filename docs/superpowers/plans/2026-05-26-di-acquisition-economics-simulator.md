# DI Acquisition Economics Simulator — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:subagent-driven-development` (recommended) or `superpowers:executing-plans` to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build an interactive CAC-to-LTV simulator that takes synthetic acquisition + client activity data, computes per-channel retention/LTV/payback, and lets the user reallocate a fixed acquisition budget across channels to see live P&L impact and SCALE/HOLD/CUT verdicts.

**Architecture:** Standalone repo. Python (offline) generates synthetic data → computes retention curves, LTV, CAC, payback per channel × segment → exports JSON. React+Vite SPA imports the JSON and runs the budget-allocation simulator client-side (no backend at demo time). Mirrors patterns from `MarketingAnalytics/m02_clv/` (Tailwind, Recharts, debounced sliders, badge component) but trades the FastAPI+Express stack for static JSON to make the interview demo bulletproof.

**Tech Stack:** Python 3.11 + pandas + numpy + lifelines (survival curves) + pytest. React 18 + Vite + TailwindCSS + Recharts. Own venv at `.venv/` inside the project.

---

## Context

**Why this is being built:** The user is preparing for a Direct Investing acquisition-strategy role. The JD emphasizes (a) CAC-to-LTV optimization across channels and segments, (b) P&L ownership and forecasting, (c) breaking strategic problems into parts, (d) deep-dive analytics and opportunity sizing, and (e) connecting tactics to strategy. A working artifact demonstrates these five capabilities more credibly than résumé bullets — and lets the user walk an interviewer through the entire decomposition: raw data → retention → LTV → LTV:CAC → budget simulator → strategic readout.

**The reframe driving the build:** Not *"How many clients did we acquire?"* but *"Which acquisition dollars compound into net-asset growth, and which ones churn before they pay back?"*

**Demo constraint:** Must load in <3 seconds and tell one sharp story (e.g., *"referral is underfunded; paid search is leaking budget to churners"*). Demo-tight, not comprehensive.

**Synthetic data only.** No real client data. The generator embeds deliberate signal: branch channel = higher CAC but stickier HNW clients; paid search = cheap CAC but high early churn. This gives the demo a story to discover, not just numbers to display.

---

## Defaults (Locked)

| Parameter | Value |
|---|---|
| Channels | `paid_search`, `referral`, `branch`, `affiliate`, `organic` |
| Segments | `mass`, `mass_affluent`, `self_directed_active`, `HNW` |
| LTV horizon | 36 months |
| Annual discount rate | 10% (monthly = 0.10/12) |
| Verdict thresholds | SCALE: LTV:CAC ≥ 3.0 · HOLD: 1.5–3.0 · CUT: < 1.5 |
| Cohort size in synthetic data | ~5,000 clients across 24 acquisition months |
| Default annual acquisition budget | $5,000,000 |

These live as constants in `python/constants.py` and `app/client/src/lib/constants.js`. The engineer can flex any of them, but should change them in those two files only.

---

## File Structure

```
DirectInvestingAcquisitionStrategy/
├── README.md
├── .gitignore
├── requirements.txt
├── pyproject.toml                 # pytest config + black
├── .venv/                         # local venv (gitignored)
│
├── python/
│   ├── __init__.py
│   ├── constants.py               # CHANNELS, SEGMENTS, HORIZON, DISCOUNT, THRESHOLDS
│   ├── generate_data.py           # synthetic acquisitions.csv + client_activity.csv
│   ├── retention.py               # per-channel × segment retention curves
│   ├── ltv.py                     # discounted LTV calc
│   ├── economics.py               # CAC, payback, LTV:CAC, verdict per channel
│   ├── build_artifacts.py         # entry: runs all of the above → JSON
│   └── readout.py                 # generates strategic_readout.md
│
├── tests/
│   ├── test_generate_data.py
│   ├── test_retention.py
│   ├── test_ltv.py
│   └── test_economics.py
│
├── data/
│   ├── raw/                       # acquisitions.csv, client_activity.csv (generated)
│   └── processed/                 # intermediate parquet (optional)
│
└── app/client/                    # Vite + React
    ├── package.json
    ├── vite.config.js
    ├── tailwind.config.js
    ├── postcss.config.js
    ├── index.html
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── index.css              # tailwind directives
        ├── data/
        │   ├── channels.json      # built by build_artifacts.py
        │   └── readout.md         # built by readout.py
        ├── lib/
        │   ├── constants.js       # COLORS, VERDICT_THRESHOLDS, DEFAULTS
        │   ├── simulator.js       # client-side P&L math
        │   └── format.js          # currency, %, months formatters
        ├── components/
        │   ├── Sidebar.jsx
        │   ├── StatCard.jsx
        │   ├── VerdictBadge.jsx   # SCALE / HOLD / CUT pill
        │   ├── RetentionChart.jsx # Recharts line chart
        │   └── AllocationSlider.jsx
        └── views/
            ├── ChannelView.jsx    # per-channel deep dive
            ├── SimulatorView.jsx  # the headline budget allocator
            └── ReadoutView.jsx    # auto-generated 1-pager
```

**Patterns to copy verbatim from `MarketingAnalytics/m02_clv/app/client/`:**
- `components/Sidebar.jsx` → adapt nav items to Channels / Simulator / Readout
- `components/SliderControl.jsx` → use as the base for `AllocationSlider.jsx`
- `components/CLVBadge.jsx` → rename to `VerdictBadge.jsx`, change palette
- `lib/constants.js` → use the same shape (color maps, defaults)
- `lib/hooks.js` debounce pattern → simpler since all math is local

---

## Task List

Each task is bite-sized. Python tasks use TDD (test → fail → implement → pass → commit). React tasks use visual verification (Playwright MCP screenshot in browser) because UI doesn't TDD cleanly.

### Task 1: Project scaffold

**Files:**
- Create: `DirectInvestingAcquisitionStrategy/README.md`
- Create: `.gitignore`
- Create: `requirements.txt`
- Create: `pyproject.toml`
- Create: `python/__init__.py`
- Create: `python/constants.py`

- [ ] **Step 1: Create directory tree and venv**

```bash
cd /Users/aayan/zzLearnAndCreate/DirectInvestingAcquisitionStrategy
mkdir -p python tests data/raw data/processed app/client/src/{components,views,lib,data}
python3.11 -m venv .venv
source .venv/bin/activate
```

- [ ] **Step 2: Write `requirements.txt`**

```
pandas==2.2.2
numpy==1.26.4
lifelines==0.28.0
pytest==8.2.0
black==24.4.2
```

- [ ] **Step 3: Install**

```bash
pip install -r requirements.txt
```

Expected: clean install, no errors.

- [ ] **Step 4: Write `python/constants.py`**

```python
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
    "paid_search":  {"base_cac": 280, "monthly_churn": 0.085, "segment_mix": [0.55, 0.30, 0.12, 0.03]},
    "referral":     {"base_cac": 95,  "monthly_churn": 0.025, "segment_mix": [0.20, 0.35, 0.30, 0.15]},
    "branch":       {"base_cac": 520, "monthly_churn": 0.018, "segment_mix": [0.10, 0.25, 0.25, 0.40]},
    "affiliate":    {"base_cac": 210, "monthly_churn": 0.060, "segment_mix": [0.45, 0.35, 0.15, 0.05]},
    "organic":      {"base_cac": 35,  "monthly_churn": 0.045, "segment_mix": [0.40, 0.35, 0.20, 0.05]},
}

# Avg monthly fee revenue per client by segment, before churn
SEGMENT_MONTHLY_REVENUE: Final = {
    "mass":                  12,
    "mass_affluent":         42,
    "self_directed_active":  85,
    "HNW":                   210,
}

DEFAULT_ANNUAL_BUDGET: Final = 5_000_000
DEFAULT_ALLOCATION: Final = {
    "paid_search": 0.40, "referral": 0.15, "branch": 0.25, "affiliate": 0.10, "organic": 0.10,
}

RANDOM_SEED: Final = 42
```

- [ ] **Step 5: Write `pyproject.toml`**

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]

[tool.black]
line-length = 100
```

- [ ] **Step 6: Write `.gitignore`**

```
.venv/
__pycache__/
*.pyc
.pytest_cache/
node_modules/
dist/
data/raw/*.csv
data/processed/
.DS_Store
```

- [ ] **Step 7: Commit**

```bash
git init
git add -A
git commit -m "chore: scaffold project structure and constants"
```

---

### Task 2: Synthetic data generator (TDD)

**Files:**
- Create: `python/generate_data.py`
- Test: `tests/test_generate_data.py`

- [ ] **Step 1: Write the failing test**

```python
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
    # Month 0 (acquisition month): everyone active
    month0 = act[act["month_index"] == 0]
    assert month0["active"].all()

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
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_generate_data.py -v
```

Expected: FAIL with `ModuleNotFoundError` on `python.generate_data`.

- [ ] **Step 3: Implement `python/generate_data.py`**

```python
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
        seg = rng.choice(SEGMENTS, p=prof["segment_mix"])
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


def generate_activity(acquisitions: pd.DataFrame, horizon_months: int = 36) -> pd.DataFrame:
    """For each client, simulate monthly active/churn + revenue until churn or horizon."""
    rng = np.random.default_rng(RANDOM_SEED + 1)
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
                active = rng.random() > p and rows[-1]["active"]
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
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_generate_data.py -v
```

Expected: 4 PASS.

- [ ] **Step 5: Generate the actual data files**

```bash
python -m python.generate_data
ls -la data/raw/
```

Expected: `acquisitions.csv` (~5000 rows) and `client_activity.csv` (~60–120K rows).

- [ ] **Step 6: Commit**

```bash
git add python/generate_data.py tests/test_generate_data.py
git commit -m "feat: synthetic acquisition + client activity generator with embedded channel signal"
```

---

### Task 3: Retention curves (TDD)

**Files:**
- Create: `python/retention.py`
- Test: `tests/test_retention.py`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_retention.py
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
            assert curve[i] <= curve[i-1] + 1e-9, f"{ch} not monotone at month {i}"
        assert 0.0 <= curve[-1] <= 1.0

def test_branch_curve_above_paid_search_curve():
    acq = generate_acquisitions(n_clients=5000, seed=42)
    act = generate_activity(acq, horizon_months=LTV_HORIZON_MONTHS)
    curves = retention_curve_by_channel(acq, act, horizon=LTV_HORIZON_MONTHS)
    # Branch should be above paid_search at every month after the first few
    for m in range(6, LTV_HORIZON_MONTHS):
        assert curves["branch"][m] > curves["paid_search"][m]
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_retention.py -v
```

Expected: FAIL on import.

- [ ] **Step 3: Implement `python/retention.py`**

```python
"""Kaplan-Meier-style retention curves by channel. Uses observed activity, not model fit."""
import pandas as pd
from typing import Dict, List
from python.constants import CHANNELS

def retention_curve_by_channel(
    acquisitions: pd.DataFrame,
    activity: pd.DataFrame,
    horizon: int = 36,
) -> Dict[str, List[float]]:
    """Return {channel: [retention_m0, retention_m1, ..., retention_m{horizon-1}]}."""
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
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_retention.py -v
```

Expected: 2 PASS.

- [ ] **Step 5: Commit**

```bash
git add python/retention.py tests/test_retention.py
git commit -m "feat: per-channel retention curves from observed activity"
```

---

### Task 4: LTV computation (TDD)

**Files:**
- Create: `python/ltv.py`
- Test: `tests/test_ltv.py`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_ltv.py
import math
from python.ltv import discounted_ltv

def test_discounted_ltv_no_churn_no_discount():
    # Flat $100/mo revenue, retention=1.0 for 12 months, discount=0 → $1200
    retention = [1.0] * 12
    ltv = discounted_ltv(monthly_revenue=100.0, retention=retention, monthly_discount=0.0)
    assert math.isclose(ltv, 1200.0, rel_tol=1e-6)

def test_discounted_ltv_with_churn():
    # 50% retention each month, no discount: $100 * (1 + 0.5 + 0.25 + ...) → $200 in limit
    retention = [0.5 ** i for i in range(60)]
    ltv = discounted_ltv(monthly_revenue=100.0, retention=retention, monthly_discount=0.0)
    assert 195 < ltv < 200

def test_discount_reduces_ltv():
    retention = [1.0] * 36
    no_disc = discounted_ltv(100.0, retention, monthly_discount=0.0)
    with_disc = discounted_ltv(100.0, retention, monthly_discount=0.10/12)
    assert with_disc < no_disc
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_ltv.py -v
```

Expected: FAIL on import.

- [ ] **Step 3: Implement `python/ltv.py`**

```python
"""Discounted LTV: sum over months of (retention_m * revenue_m) / (1 + r)^m."""
from typing import List

def discounted_ltv(monthly_revenue: float, retention: List[float], monthly_discount: float) -> float:
    total = 0.0
    for m, r in enumerate(retention):
        total += (monthly_revenue * r) / ((1.0 + monthly_discount) ** m)
    return total
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_ltv.py -v
```

Expected: 3 PASS.

- [ ] **Step 5: Commit**

```bash
git add python/ltv.py tests/test_ltv.py
git commit -m "feat: discounted LTV calculation"
```

---

### Task 5: Per-channel economics + verdict (TDD)

**Files:**
- Create: `python/economics.py`
- Test: `tests/test_economics.py`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_economics.py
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

def test_branch_has_higher_ltv_cac_or_at_least_higher_ltv_than_paid_search():
    """Story we want to surface in the demo."""
    from python.generate_data import generate_acquisitions, generate_activity
    acq = generate_acquisitions(n_clients=5000, seed=42)
    act = generate_activity(acq, horizon_months=36)
    econ = compute_channel_economics(acq, act)
    assert econ["branch"]["ltv"] > econ["paid_search"]["ltv"]
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_economics.py -v
```

Expected: FAIL on import.

- [ ] **Step 3: Implement `python/economics.py`**

```python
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
    if ltv_cac >= VERDICT_SCALE_MIN:
        return "SCALE"
    if ltv_cac >= VERDICT_HOLD_MIN:
        return "HOLD"
    return "CUT"


def compute_channel_economics(
    acquisitions: pd.DataFrame,
    activity: pd.DataFrame,
) -> Dict[str, dict]:
    curves = retention_curve_by_channel(acquisitions, activity, horizon=LTV_HORIZON_MONTHS)
    merged = activity.merge(acquisitions[["client_id", "channel", "segment", "cac"]], on="client_id")
    out: Dict[str, dict] = {}
    for ch in CHANNELS:
        ch_acq = acquisitions[acquisitions["channel"] == ch]
        cac = float(ch_acq["cac"].mean())
        # Segment mix
        seg_mix = (ch_acq["segment"].value_counts(normalize=True)
                   .reindex(SEGMENTS).fillna(0.0).to_dict())
        # Blended monthly revenue per active client (weighted by segment mix)
        blended_rev = sum(seg_mix[s] * SEGMENT_MONTHLY_REVENUE[s] for s in SEGMENTS)
        retention = curves[ch]
        ltv = discounted_ltv(blended_rev, retention, MONTHLY_DISCOUNT_RATE)
        ltv_cac = ltv / cac if cac > 0 else 0.0
        # Cumulative undiscounted revenue per acquired client (for payback)
        cumulative = []
        running = 0.0
        for m, r in enumerate(retention):
            running += blended_rev * r
            cumulative.append(round(running, 2))
        # Payback = first month where cumulative revenue >= CAC
        payback = next((m + 1 for m, c in enumerate(cumulative) if c >= cac), LTV_HORIZON_MONTHS + 1)
        out[ch] = {
            "cac": round(cac, 2),
            "ltv": round(ltv, 2),
            "ltv_cac": round(ltv_cac, 3),
            "payback_months": payback,
            "verdict": verdict_for(ltv_cac),
            "retention_curve": [round(x, 4) for x in retention],
            "cumulative_revenue": cumulative,
            "segment_mix": {k: round(v, 3) for k, v in seg_mix.items()},
            "blended_monthly_revenue": round(blended_rev, 2),
        }
    return out
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_economics.py -v
```

Expected: 3 PASS.

- [ ] **Step 5: Commit**

```bash
git add python/economics.py tests/test_economics.py
git commit -m "feat: per-channel economics with SCALE/HOLD/CUT verdict and payback"
```

---

### Task 6: Build artifacts (JSON export)

**Files:**
- Create: `python/build_artifacts.py`

- [ ] **Step 1: Implement `python/build_artifacts.py`**

```python
"""Entry point: generates data, computes economics, writes channels.json for the React app."""
import json
from pathlib import Path
from python.generate_data import generate_acquisitions, generate_activity
from python.economics import compute_channel_economics
from python.constants import DEFAULT_ANNUAL_BUDGET, DEFAULT_ALLOCATION, CHANNELS, LTV_HORIZON_MONTHS

OUT_PATH = Path("app/client/src/data/channels.json")


def main():
    print("Generating synthetic data...")
    acq = generate_acquisitions()
    act = generate_activity(acq)
    Path("data/raw").mkdir(parents=True, exist_ok=True)
    acq.to_csv("data/raw/acquisitions.csv", index=False)
    act.to_csv("data/raw/client_activity.csv", index=False)

    print("Computing per-channel economics...")
    econ = compute_channel_economics(acq, act)

    payload = {
        "horizon_months": LTV_HORIZON_MONTHS,
        "default_annual_budget": DEFAULT_ANNUAL_BUDGET,
        "default_allocation": DEFAULT_ALLOCATION,
        "channels": [
            {"id": ch, "name": ch.replace("_", " ").title(), **econ[ch]}
            for ch in CHANNELS
        ],
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_PATH, "w") as f:
        json.dump(payload, f, indent=2)
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run end-to-end**

```bash
python -m python.build_artifacts
cat app/client/src/data/channels.json | head -50
```

Expected: JSON with 5 channel entries, each with cac/ltv/verdict/etc. populated.

- [ ] **Step 3: Sanity-check the story**

```bash
python -c "
import json
d = json.load(open('app/client/src/data/channels.json'))
for c in d['channels']:
    print(f\"{c['id']:15s} CAC \${c['cac']:6.0f}  LTV \${c['ltv']:7.0f}  L:C {c['ltv_cac']:5.2f}  payback {c['payback_months']:2d}mo  {c['verdict']}\")
"
```

Expected output something like:

```
paid_search     CAC $  280  LTV $   500  L:C  1.79  payback 25mo  HOLD
referral        CAC $   95  LTV $  1100  L:C 11.6   payback  3mo  SCALE
branch          CAC $  520  LTV $  3200  L:C  6.15  payback 11mo  SCALE
affiliate       CAC $  210  LTV $   650  L:C  3.10  payback 18mo  SCALE
organic         CAC $   35  LTV $   780  L:C 22.3   payback  2mo  SCALE
```

If paid_search isn't HOLD/CUT and branch isn't SCALE, the story is muddy — tune `CHANNEL_PROFILES` in `constants.py` until the demo tells a clear story.

- [ ] **Step 4: Commit**

```bash
git add python/build_artifacts.py app/client/src/data/channels.json
git commit -m "feat: build_artifacts entry point exports channels.json for frontend"
```

---

### Task 7: React scaffold

**Files:**
- Create: `app/client/package.json`
- Create: `app/client/vite.config.js`
- Create: `app/client/tailwind.config.js`
- Create: `app/client/postcss.config.js`
- Create: `app/client/index.html`
- Create: `app/client/src/main.jsx`
- Create: `app/client/src/App.jsx`
- Create: `app/client/src/index.css`
- Create: `app/client/src/lib/constants.js`
- Create: `app/client/src/lib/format.js`

- [ ] **Step 1: Scaffold with Vite**

```bash
cd app/client
npm create vite@latest . -- --template react
```

When prompted about non-empty dir, choose "Ignore files and continue". Accept defaults.

- [ ] **Step 2: Install Tailwind + Recharts**

```bash
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
npm install recharts
```

- [ ] **Step 3: Configure Tailwind**

`app/client/tailwind.config.js`:

```js
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: { extend: {} },
  plugins: [],
};
```

`app/client/src/index.css` (replace contents):

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

body { font-family: ui-sans-serif, system-ui, -apple-system, sans-serif; }
```

- [ ] **Step 4: Write `src/lib/constants.js`**

```js
// MUST stay in sync with python/constants.py
export const CHANNELS = ["paid_search", "referral", "branch", "affiliate", "organic"];

export const VERDICT_COLORS = {
  SCALE: "#16a34a",   // green-600
  HOLD:  "#ca8a04",   // yellow-600
  CUT:   "#dc2626",   // red-600
};

export const CHANNEL_COLORS = {
  paid_search: "#3b82f6",
  referral:    "#10b981",
  branch:      "#8b5cf6",
  affiliate:   "#f59e0b",
  organic:     "#ec4899",
};
```

- [ ] **Step 5: Write `src/lib/format.js`**

```js
export const fmtUSD = (n) =>
  new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(n);

export const fmtUSDc = (n) =>
  new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 2 }).format(n);

export const fmtPct = (n) => `${(n * 100).toFixed(1)}%`;
export const fmtMonths = (n) => `${n} mo`;
export const fmtRatio = (n) => `${n.toFixed(2)}x`;
```

- [ ] **Step 6: Write `src/App.jsx`**

```jsx
import { useState } from "react";
import Sidebar from "./components/Sidebar";
import ChannelView from "./views/ChannelView";
import SimulatorView from "./views/SimulatorView";
import ReadoutView from "./views/ReadoutView";
import channelsData from "./data/channels.json";

const VIEWS = {
  simulator: { label: "Budget Simulator", Component: SimulatorView },
  channels:  { label: "Channels",         Component: ChannelView  },
  readout:   { label: "Strategic Readout", Component: ReadoutView },
};

export default function App() {
  const [view, setView] = useState("simulator");
  const View = VIEWS[view].Component;
  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar current={view} onSelect={setView} views={VIEWS} />
      <main className="flex-1 p-8 overflow-auto">
        <View data={channelsData} />
      </main>
    </div>
  );
}
```

- [ ] **Step 7: Start dev server and verify scaffold renders**

```bash
npm run dev
```

Use the Playwright MCP to navigate to `http://localhost:5173` and screenshot. Expected: page renders without errors, even if sidebar/views are placeholder.

- [ ] **Step 8: Commit**

```bash
cd ../..
git add app/client/
git commit -m "feat: scaffold React+Vite+Tailwind+Recharts app shell"
```

---

### Task 8: Sidebar + StatCard + VerdictBadge components

**Files:**
- Create: `app/client/src/components/Sidebar.jsx`
- Create: `app/client/src/components/StatCard.jsx`
- Create: `app/client/src/components/VerdictBadge.jsx`

- [ ] **Step 1: Write `Sidebar.jsx`**

```jsx
export default function Sidebar({ current, onSelect, views }) {
  return (
    <aside className="w-64 bg-slate-900 text-slate-100 p-6 flex flex-col">
      <div className="mb-8">
        <h1 className="text-lg font-semibold">DI Acquisition</h1>
        <p className="text-xs text-slate-400">Economics Simulator</p>
      </div>
      <nav className="flex flex-col gap-1">
        {Object.entries(views).map(([key, { label }]) => (
          <button
            key={key}
            onClick={() => onSelect(key)}
            className={`text-left px-3 py-2 rounded-md text-sm transition ${
              current === key ? "bg-slate-700 text-white" : "text-slate-300 hover:bg-slate-800"
            }`}
          >
            {label}
          </button>
        ))}
      </nav>
    </aside>
  );
}
```

- [ ] **Step 2: Write `StatCard.jsx`**

```jsx
export default function StatCard({ label, value, sublabel, accent }) {
  return (
    <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-4">
      <div className="text-xs uppercase tracking-wide text-slate-500">{label}</div>
      <div className={`text-2xl font-semibold mt-1 ${accent || "text-slate-900"}`}>{value}</div>
      {sublabel && <div className="text-xs text-slate-500 mt-1">{sublabel}</div>}
    </div>
  );
}
```

- [ ] **Step 3: Write `VerdictBadge.jsx`**

```jsx
import { VERDICT_COLORS } from "../lib/constants";

export default function VerdictBadge({ verdict }) {
  return (
    <span
      className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold text-white"
      style={{ backgroundColor: VERDICT_COLORS[verdict] || "#64748b" }}
    >
      {verdict}
    </span>
  );
}
```

- [ ] **Step 4: Verify in browser** (Playwright screenshot of any view that imports these — even an empty SimulatorView that renders `<VerdictBadge verdict="SCALE" />`).

- [ ] **Step 5: Commit**

```bash
git add app/client/src/components/
git commit -m "feat: Sidebar, StatCard, VerdictBadge components"
```

---

### Task 9: Client-side simulator math

**Files:**
- Create: `app/client/src/lib/simulator.js`

- [ ] **Step 1: Implement `simulator.js`**

```js
/**
 * Run the budget allocation simulation entirely client-side.
 * Input: channels array (from channels.json), allocation { channel_id: fraction }, totalBudget.
 * Output: per-channel + blended results.
 */
export function runSimulation({ channels, allocation, totalBudget }) {
  const perChannel = channels.map((c) => {
    const spend = totalBudget * (allocation[c.id] ?? 0);
    const clientsAcquired = c.cac > 0 ? spend / c.cac : 0;
    const ltvContribution = clientsAcquired * c.ltv;
    const month12Revenue = clientsAcquired * (c.cumulative_revenue[11] ?? 0);
    return {
      id: c.id,
      name: c.name,
      spend,
      clientsAcquired,
      ltvContribution,
      month12Revenue,
      cac: c.cac,
      ltv: c.ltv,
      ltvCac: c.ltv_cac,
      verdict: c.verdict,
      paybackMonths: c.payback_months,
    };
  });

  const totalSpend = perChannel.reduce((s, x) => s + x.spend, 0);
  const totalClients = perChannel.reduce((s, x) => s + x.clientsAcquired, 0);
  const totalLtv = perChannel.reduce((s, x) => s + x.ltvContribution, 0);
  const totalM12Revenue = perChannel.reduce((s, x) => s + x.month12Revenue, 0);

  return {
    perChannel,
    blended: {
      totalSpend,
      totalClients,
      totalLtv,
      totalM12Revenue,
      blendedCac: totalClients > 0 ? totalSpend / totalClients : 0,
      blendedLtvCac: totalSpend > 0 ? totalLtv / totalSpend : 0,
      m12PnLContribution: totalM12Revenue - totalSpend,
    },
  };
}

export function normalizeAllocation(allocation) {
  const sum = Object.values(allocation).reduce((s, v) => s + v, 0);
  if (sum === 0) return allocation;
  return Object.fromEntries(Object.entries(allocation).map(([k, v]) => [k, v / sum]));
}
```

- [ ] **Step 2: Quick smoke check in browser console**

Add a temporary `console.log(runSimulation({...}))` in `App.jsx`, reload, verify numbers look right. Remove the log.

- [ ] **Step 3: Commit**

```bash
git add app/client/src/lib/simulator.js
git commit -m "feat: client-side budget allocation simulator"
```

---

### Task 10: AllocationSlider component

**Files:**
- Create: `app/client/src/components/AllocationSlider.jsx`

- [ ] **Step 1: Implement**

```jsx
import { fmtUSD, fmtPct } from "../lib/format";
import { CHANNEL_COLORS } from "../lib/constants";

export default function AllocationSlider({ channelId, name, fraction, totalBudget, onChange }) {
  const color = CHANNEL_COLORS[channelId] || "#64748b";
  const spend = totalBudget * fraction;
  return (
    <div className="bg-white rounded-lg border border-slate-200 p-4">
      <div className="flex justify-between items-center mb-2">
        <div className="flex items-center gap-2">
          <span className="w-3 h-3 rounded-full" style={{ backgroundColor: color }} />
          <span className="font-medium text-slate-800">{name}</span>
        </div>
        <div className="text-right">
          <div className="text-sm font-semibold text-slate-900">{fmtUSD(spend)}</div>
          <div className="text-xs text-slate-500">{fmtPct(fraction)}</div>
        </div>
      </div>
      <input
        type="range"
        min="0"
        max="1"
        step="0.01"
        value={fraction}
        onChange={(e) => onChange(channelId, parseFloat(e.target.value))}
        className="w-full accent-slate-700"
      />
    </div>
  );
}
```

- [ ] **Step 2: Commit**

```bash
git add app/client/src/components/AllocationSlider.jsx
git commit -m "feat: AllocationSlider component"
```

---

### Task 11: SimulatorView (the headline screen)

**Files:**
- Create: `app/client/src/views/SimulatorView.jsx`

- [ ] **Step 1: Implement**

```jsx
import { useMemo, useState } from "react";
import StatCard from "../components/StatCard";
import VerdictBadge from "../components/VerdictBadge";
import AllocationSlider from "../components/AllocationSlider";
import { runSimulation, normalizeAllocation } from "../lib/simulator";
import { fmtUSD, fmtRatio, fmtMonths } from "../lib/format";

export default function SimulatorView({ data }) {
  const [budget, setBudget] = useState(data.default_annual_budget);
  const [allocation, setAllocation] = useState(data.default_allocation);

  const sim = useMemo(
    () => runSimulation({
      channels: data.channels,
      allocation: normalizeAllocation(allocation),
      totalBudget: budget,
    }),
    [data, allocation, budget]
  );

  const onSliderChange = (channelId, fraction) =>
    setAllocation((prev) => ({ ...prev, [channelId]: fraction }));

  return (
    <div className="max-w-6xl">
      <header className="mb-6">
        <h2 className="text-2xl font-semibold text-slate-900">Budget Simulator</h2>
        <p className="text-sm text-slate-600">
          Allocate the annual acquisition budget across channels. P&L updates live.
        </p>
      </header>

      <section className="mb-6 bg-white rounded-lg border border-slate-200 p-4">
        <label className="text-xs uppercase tracking-wide text-slate-500">Annual Budget</label>
        <input
          type="number"
          value={budget}
          step={100000}
          onChange={(e) => setBudget(parseFloat(e.target.value) || 0)}
          className="block mt-1 text-2xl font-semibold w-64 border-b border-slate-300 focus:outline-none focus:border-slate-700"
        />
      </section>

      <section className="grid grid-cols-4 gap-4 mb-6">
        <StatCard label="Clients Acquired" value={Math.round(sim.blended.totalClients).toLocaleString()} />
        <StatCard label="Blended CAC" value={fmtUSD(sim.blended.blendedCac)} />
        <StatCard
          label="Blended LTV:CAC"
          value={fmtRatio(sim.blended.blendedLtvCac)}
          accent={sim.blended.blendedLtvCac >= 3 ? "text-green-600" : sim.blended.blendedLtvCac >= 1.5 ? "text-yellow-600" : "text-red-600"}
        />
        <StatCard
          label="12-mo P&L"
          value={fmtUSD(sim.blended.m12PnLContribution)}
          accent={sim.blended.m12PnLContribution >= 0 ? "text-green-600" : "text-red-600"}
          sublabel="Revenue - Spend"
        />
      </section>

      <section className="grid grid-cols-2 gap-4 mb-6">
        {data.channels.map((c) => (
          <AllocationSlider
            key={c.id}
            channelId={c.id}
            name={c.name}
            fraction={allocation[c.id] ?? 0}
            totalBudget={budget}
            onChange={onSliderChange}
          />
        ))}
      </section>

      <section className="bg-white rounded-lg border border-slate-200 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-slate-50 text-slate-600 uppercase text-xs">
            <tr>
              <th className="text-left px-4 py-2">Channel</th>
              <th className="text-right px-4 py-2">Spend</th>
              <th className="text-right px-4 py-2">Clients</th>
              <th className="text-right px-4 py-2">CAC</th>
              <th className="text-right px-4 py-2">LTV</th>
              <th className="text-right px-4 py-2">LTV:CAC</th>
              <th className="text-right px-4 py-2">Payback</th>
              <th className="text-center px-4 py-2">Verdict</th>
            </tr>
          </thead>
          <tbody>
            {sim.perChannel.map((c) => (
              <tr key={c.id} className="border-t border-slate-100">
                <td className="px-4 py-2 font-medium text-slate-800">{c.name}</td>
                <td className="px-4 py-2 text-right">{fmtUSD(c.spend)}</td>
                <td className="px-4 py-2 text-right">{Math.round(c.clientsAcquired).toLocaleString()}</td>
                <td className="px-4 py-2 text-right">{fmtUSD(c.cac)}</td>
                <td className="px-4 py-2 text-right">{fmtUSD(c.ltv)}</td>
                <td className="px-4 py-2 text-right">{fmtRatio(c.ltvCac)}</td>
                <td className="px-4 py-2 text-right">{fmtMonths(c.paybackMonths)}</td>
                <td className="px-4 py-2 text-center"><VerdictBadge verdict={c.verdict} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  );
}
```

- [ ] **Step 2: Visual verify in browser**

Run `npm run dev`, open `http://localhost:5173`. Use Playwright MCP to:
- Screenshot the default state. Confirm the 4 KPIs render, 5 sliders render, the table shows 5 rows with verdict badges.
- Drag the paid_search slider to 0, branch to higher. Confirm KPIs change.
- Try setting budget to $10M. Confirm spends scale.

- [ ] **Step 3: Commit**

```bash
git add app/client/src/views/SimulatorView.jsx
git commit -m "feat: SimulatorView with live budget allocation + verdict table"
```

---

### Task 12: RetentionChart + ChannelView

**Files:**
- Create: `app/client/src/components/RetentionChart.jsx`
- Create: `app/client/src/views/ChannelView.jsx`

- [ ] **Step 1: Implement `RetentionChart.jsx`**

```jsx
import { LineChart, Line, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer } from "recharts";
import { CHANNEL_COLORS } from "../lib/constants";

export default function RetentionChart({ channels }) {
  // channels: array of { id, name, retention_curve: number[] }
  const horizon = channels[0]?.retention_curve.length ?? 36;
  const rows = Array.from({ length: horizon }, (_, m) => {
    const row = { month: m };
    channels.forEach((c) => { row[c.id] = c.retention_curve[m]; });
    return row;
  });

  return (
    <ResponsiveContainer width="100%" height={300}>
      <LineChart data={rows} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
        <XAxis dataKey="month" label={{ value: "Month", position: "insideBottom", offset: -5 }} />
        <YAxis tickFormatter={(v) => `${(v * 100).toFixed(0)}%`} domain={[0, 1]} />
        <Tooltip formatter={(v) => `${(v * 100).toFixed(1)}%`} />
        <Legend />
        {channels.map((c) => (
          <Line
            key={c.id}
            type="monotone"
            dataKey={c.id}
            name={c.name}
            stroke={CHANNEL_COLORS[c.id]}
            dot={false}
            strokeWidth={2}
          />
        ))}
      </LineChart>
    </ResponsiveContainer>
  );
}
```

- [ ] **Step 2: Implement `ChannelView.jsx`**

```jsx
import StatCard from "../components/StatCard";
import VerdictBadge from "../components/VerdictBadge";
import RetentionChart from "../components/RetentionChart";
import { fmtUSD, fmtRatio, fmtMonths, fmtPct } from "../lib/format";

export default function ChannelView({ data }) {
  return (
    <div className="max-w-6xl">
      <header className="mb-6">
        <h2 className="text-2xl font-semibold text-slate-900">Channels</h2>
        <p className="text-sm text-slate-600">
          Per-channel acquisition economics and retention dynamics.
        </p>
      </header>

      <section className="bg-white rounded-lg border border-slate-200 p-4 mb-6">
        <h3 className="text-sm font-semibold text-slate-700 mb-3">Retention by channel</h3>
        <RetentionChart channels={data.channels} />
      </section>

      <section className="grid grid-cols-1 gap-4">
        {data.channels.map((c) => (
          <div key={c.id} className="bg-white rounded-lg border border-slate-200 p-4">
            <div className="flex justify-between items-start mb-3">
              <div>
                <h3 className="text-lg font-semibold text-slate-900">{c.name}</h3>
                <p className="text-xs text-slate-500">
                  Segment mix: {Object.entries(c.segment_mix).map(([s, p]) => `${s} ${fmtPct(p)}`).join(" · ")}
                </p>
              </div>
              <VerdictBadge verdict={c.verdict} />
            </div>
            <div className="grid grid-cols-4 gap-3">
              <StatCard label="CAC" value={fmtUSD(c.cac)} />
              <StatCard label="LTV (36mo)" value={fmtUSD(c.ltv)} />
              <StatCard label="LTV:CAC" value={fmtRatio(c.ltv_cac)} />
              <StatCard label="Payback" value={fmtMonths(c.payback_months)} />
            </div>
          </div>
        ))}
      </section>
    </div>
  );
}
```

- [ ] **Step 3: Visual verify**

Screenshot the Channels view. Confirm the retention chart shows 5 colored lines diverging over time (branch + referral high, paid_search drops fast), and each channel card shows correct numbers + verdict badge.

- [ ] **Step 4: Commit**

```bash
git add app/client/src/components/RetentionChart.jsx app/client/src/views/ChannelView.jsx
git commit -m "feat: ChannelView with retention chart and per-channel cards"
```

---

### Task 13: Strategic Readout (auto-generated 1-pager)

**Files:**
- Create: `python/readout.py`
- Create: `app/client/src/views/ReadoutView.jsx`

- [ ] **Step 1: Implement `python/readout.py`**

```python
"""Auto-generates a strategic 1-pager from channel economics."""
import json
from pathlib import Path
from python.generate_data import generate_acquisitions, generate_activity
from python.economics import compute_channel_economics

OUT_PATH = Path("app/client/src/data/readout.md")


def main():
    acq = generate_acquisitions()
    act = generate_activity(acq)
    econ = compute_channel_economics(acq, act)

    ranked = sorted(econ.items(), key=lambda kv: kv[1]["ltv_cac"], reverse=True)
    top_id, top = ranked[0]
    worst_id, worst = ranked[-1]
    underfunded = [(cid, e) for cid, e in econ.items() if e["verdict"] == "SCALE" and e["payback_months"] <= 12]

    md = f"""# Strategic Readout

## Headline

**{top_id.replace('_', ' ').title()} is our highest-leverage acquisition channel** at {top["ltv_cac"]:.2f}x LTV:CAC with a {top["payback_months"]}-month payback. Today it's likely underfunded relative to its return profile.

**{worst_id.replace('_', ' ').title()} is our weakest channel** at {worst["ltv_cac"]:.2f}x LTV:CAC ({worst["verdict"]}). Each dollar spent there delivers a fraction of what the same dollar returns from {top_id.replace('_', ' ')}.

## The opportunity

Reallocating spend from {worst_id.replace('_', ' ')} toward the SCALE channels below would lift blended LTV:CAC without changing the budget. The arithmetic is simple: same dollars in, more retained client revenue out.

## SCALE — fund more
{chr(10).join(f"- **{cid.replace('_', ' ').title()}** — LTV:CAC {e['ltv_cac']:.2f}x, payback {e['payback_months']}mo" for cid, e in econ.items() if e["verdict"] == "SCALE")}

## HOLD — maintain
{chr(10).join(f"- **{cid.replace('_', ' ').title()}** — LTV:CAC {e['ltv_cac']:.2f}x, payback {e['payback_months']}mo" for cid, e in econ.items() if e["verdict"] == "HOLD") or "- (none)"}

## CUT — defund
{chr(10).join(f"- **{cid.replace('_', ' ').title()}** — LTV:CAC {e['ltv_cac']:.2f}x, payback {e['payback_months']}mo" for cid, e in econ.items() if e["verdict"] == "CUT") or "- (none)"}

## The tradeoff to flag to leadership

CAC is observable next quarter; LTV is a 36-month bet anchored on retention assumptions. Branch and referral show the strongest economics but they're slower to scale operationally. Paid search scales fastest but compounds the least. The right blend depends on whether the goal is *net-new clients this year* or *net-asset growth over three years* — these optimize differently.

## The question I'd want more data on

Segment-level CAC. We have channel-level CAC and channel-level segment mix, but not "CAC to acquire a HNW client through branch vs. through referral." That number would let us optimize the channel mix per segment, not just in aggregate — and HNW economics dominate the LTV math.
"""
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(md)
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run it**

```bash
python -m python.readout
cat app/client/src/data/readout.md
```

Expected: readable 1-pager that names the strongest and weakest channels correctly given the data.

- [ ] **Step 3: Install `marked` for client-side markdown rendering**

```bash
cd app/client
npm install marked
cd ../..
```

- [ ] **Step 4: Implement `ReadoutView.jsx`**

```jsx
import { useEffect, useState } from "react";
import { marked } from "marked";
import readoutUrl from "../data/readout.md?url";

export default function ReadoutView() {
  const [html, setHtml] = useState("");
  useEffect(() => {
    fetch(readoutUrl).then((r) => r.text()).then((md) => setHtml(marked.parse(md)));
  }, []);
  return (
    <div className="max-w-3xl bg-white rounded-lg border border-slate-200 p-8 prose prose-slate">
      <div dangerouslySetInnerHTML={{ __html: html }} />
    </div>
  );
}
```

Install prose styling:

```bash
cd app/client
npm install -D @tailwindcss/typography
```

Update `tailwind.config.js`:

```js
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: { extend: {} },
  plugins: [require("@tailwindcss/typography")],
};
```

- [ ] **Step 5: Visual verify**

Screenshot ReadoutView. Confirm headings render, lists render, the channel names in the body match the verdicts in the simulator.

- [ ] **Step 6: Commit**

```bash
git add python/readout.py app/client/src/views/ReadoutView.jsx app/client/package.json app/client/tailwind.config.js
git commit -m "feat: auto-generated strategic readout 1-pager"
```

---

### Task 14: Top-level README + run script

**Files:**
- Create: `README.md`
- Create: `scripts/build_all.sh`

- [ ] **Step 1: Write `scripts/build_all.sh`**

```bash
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source .venv/bin/activate
python -m python.build_artifacts
python -m python.readout
echo "✓ Artifacts built. Run: cd app/client && npm run dev"
```

```bash
chmod +x scripts/build_all.sh
```

- [ ] **Step 2: Write top-level `README.md`**

```markdown
# DI Acquisition Economics Simulator

A working artifact that takes synthetic acquisition + client-activity data, computes per-channel CAC/LTV/payback economics, and lets the user reallocate budget across channels to see live P&L impact.

## Why

Reframe: not *"How many clients did we acquire?"* but *"Which acquisition dollars compound into net-asset growth, and which churn before they pay back?"*

## Stack

- **Python** (`python/`): synthetic data generation, retention curves, LTV math, JSON export
- **React + Vite + Tailwind + Recharts** (`app/client/`): the interactive simulator
- **No backend at demo time** — the React app loads pre-computed `channels.json`

## Run

```bash
# One-time setup
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cd app/client && npm install && cd ../..

# Build data + start UI
./scripts/build_all.sh
cd app/client && npm run dev
# open http://localhost:5173
```

## Demo script

1. **Open Budget Simulator** — point out the default allocation and the blended LTV:CAC.
2. **Move paid_search to 0** — watch blended LTV:CAC jump.
3. **Open Channels** — show retention curves; branch and referral hold; paid_search collapses fast.
4. **Open Strategic Readout** — close with the one-page narrative + the question to leadership.

## Project layout

See `docs/` (if added) or browse `python/` and `app/client/src/`.
```

- [ ] **Step 3: Commit**

```bash
git add README.md scripts/build_all.sh
git commit -m "docs: README + build_all script"
```

---

## Verification (end-to-end)

After all tasks complete, the demo should be runnable from a clean state:

```bash
cd /Users/aayan/zzLearnAndCreate/DirectInvestingAcquisitionStrategy
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cd app/client && npm install && cd ../..
./scripts/build_all.sh
cd app/client && npm run dev
```

Then in the browser at `http://localhost:5173`:

1. **Simulator view loads instantly** (no API spinner).
2. **Default state shows positive blended LTV:CAC** but with at least one channel marked HOLD or CUT.
3. **Dragging paid_search to 0 and branch up** lifts blended LTV:CAC; the 12-mo P&L number visibly changes.
4. **Setting budget to $10M** doubles spend per channel; clients-acquired doubles.
5. **Channels view** shows 5 retention curves: branch and referral stay high, paid_search drops below 30% by month 12.
6. **Readout view** renders markdown with branch or referral named as the headline winner.

Run the test suite:

```bash
pytest -v
```

Expected: all tests pass (4 generate_data + 2 retention + 3 ltv + 3 economics = 12 tests).

If the simulator's story is muddy (e.g., paid_search ends up SCALE), tune `CHANNEL_PROFILES` in `python/constants.py` — specifically `base_cac` and `monthly_churn` — and rerun `./scripts/build_all.sh`. The synthetic data exists to tell a clear story; if it doesn't, that's a tuning problem, not a math problem.

---

## What's intentionally NOT in scope (YAGNI)

- No backend at runtime (static JSON only)
- No authentication, no real client data
- No mobile-specific layout beyond Tailwind defaults
- No deployment (interview demo runs locally)
- No CI/CD
- No segment-level deep dive (called out as a follow-up question in the readout)
- No multi-year discounted P&L (12-month P&L is sufficient signal)
- No persistence of slider state across reloads
