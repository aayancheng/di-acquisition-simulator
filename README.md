# DI Acquisition Economics Simulator

A working artifact that takes synthetic acquisition + client-activity data, computes per-channel CAC/LTV/payback economics, and lets you reallocate the acquisition budget across channels to see live P&L impact and SCALE/HOLD/CUT verdicts per channel.

## The reframe

Not *"How many clients did we acquire?"* but *"Which acquisition dollars compound into net-asset growth, and which churn before they pay back?"*

## Stack

| Layer | Tech | Purpose |
|---|---|---|
| Data | Python + pandas + numpy | Synthetic acquisition + activity data |
| Analytics | lifelines, custom LTV math | Retention curves, discounted LTV, payback |
| Export | `build_artifacts.py` + `readout.py` | JSON + Markdown for the frontend |
| UI | React 18 + Vite + Tailwind + Recharts | Interactive budget simulator |

No backend at demo time — the React app loads pre-computed `channels.json` and runs all simulator math client-side.

## Setup (one-time)

```bash
# Python environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Frontend dependencies
cd app/client && npm install && cd ../..
```

## Run

```bash
# 1. Build data artifacts (takes ~30s for 5,000 clients × 36 months)
./scripts/build_all.sh

# 2. Start the UI
cd app/client && npm run dev
# Open: http://localhost:5173
```

## Demo script

1. **Budget Simulator** (default view) — Point out the default 40% allocation to paid_search. Note the blended LTV:CAC.
2. **Drag paid_search to 0** — Watch blended LTV:CAC jump and 12-mo P&L improve.
3. **Switch to Channels** — Show the retention curves. Branch and referral hold high; paid_search collapses by month 6.
4. **Switch to Strategic Readout** — Close with the one-page narrative: organic/referral underfunded, paid_search should be cut.
5. **The question to leadership:** "We're optimizing for blended CAC, but HNW economics dominate LTV. What's our CAC to acquire a HNW client specifically through branch vs referral?"

## Project layout

```
python/
  constants.py          # Single source of truth for all parameters
  generate_data.py      # Synthetic acquisitions + client activity
  retention.py          # Cohort retention curves by channel
  ltv.py                # Discounted LTV calculation
  economics.py          # Per-channel CAC, LTV:CAC, payback, verdict
  build_artifacts.py    # Pipeline entry: → channels.json
  readout.py            # Pipeline entry: → readout.md
tests/                  # pytest (14 tests, 100% pass)
app/client/src/
  views/SimulatorView   # Headline: budget sliders + live P&L
  views/ChannelView     # Retention chart + per-channel cards
  views/ReadoutView     # Auto-generated 1-page strategic readout
  lib/simulator.js      # All simulator math runs client-side
```

## Tests

```bash
source .venv/bin/activate
pytest -v
# 14 passed
```
