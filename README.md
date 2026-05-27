# DI Acquisition Economics Simulator

A working artifact that takes synthetic acquisition + client-activity data, computes per-channel CAC/LTV/payback economics, and lets you reallocate the acquisition budget across channels to see live P&L impact and SCALE/HOLD/CUT verdicts per channel.

## The reframe

Not *"How many clients did we acquire?"* but *"Which acquisition dollars compound into net-asset growth, and which churn before they pay back?"*

## Stack

| Layer | Tech | Purpose |
|---|---|---|
| Data | Python + pandas + numpy | Synthetic acquisition + activity data |
| Analytics | Custom cohort retention + LTV math | Retention curves, discounted LTV, payback |
| Export | `build_artifacts.py` | Runs full pipeline → `channels.json` + `readout.md` |
| UI | React 18 + Vite + Tailwind v4 + Recharts | Interactive budget simulator |

No backend at demo time — the React app loads pre-computed `channels.json` and runs all simulator math client-side.

## Channel economics (current data)

| Channel | CAC | LTV | LTV:CAC | Payback | Verdict |
|---|---|---|---|---|---|
| Paid Search | $281 | $347 | 1.23x | 13 mo | **CUT** |
| Referral | $97 | $1,592 | 16.50x | 2 mo | SCALE |
| Branch | $524 | $3,028 | 5.78x | 5 mo | SCALE |
| Affiliate | $213 | $498 | 2.34x | 7 mo | HOLD |
| Organic | $35 | $741 | 20.93x | 1 mo | SCALE |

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
5. **The question to leadership:** "We're optimising blended CAC, but HNW economics dominate LTV. What's our CAC to acquire a HNW client specifically through branch vs referral?"

## Project layout

```
python/
  constants.py          # Single source of truth for ALL parameters — change here first
  generate_data.py      # Synthetic acquisitions + client activity
  retention.py          # Cohort retention curves by channel
  ltv.py                # Discounted LTV calculation
  economics.py          # Per-channel CAC, LTV:CAC, payback, verdict
  build_artifacts.py    # Pipeline entry: → channels.json + readout.md (calls write_readout internally)
  readout.py            # generate_md(econ) / write_readout(econ) — also runnable standalone
tests/                  # pytest (14 tests, 100% pass)
app/client/src/
  views/SimulatorView   # Headline: budget sliders + live P&L
  views/ChannelView     # Retention chart + per-channel cards
  views/ReadoutView     # Auto-generated 1-page strategic readout
  lib/simulator.js      # All simulator math runs client-side
  data/channels.json    # Pre-computed by build_artifacts.py — what the React app reads
  data/readout.md       # Auto-generated strategic narrative
docs/superpowers/plans/ # Original 14-task implementation plan
```

## Tests

```bash
source .venv/bin/activate
pytest -v
# 14 passed
```

## Next up

**Executive deck** — a 5–7 slide static deck (HTML/PDF) that walks an interviewer through the same
story as the simulator: reframe → retention divergence → economics table → budget reallocation →
strategic recommendation → open question to leadership. See `CLAUDE.md` for full brief.
