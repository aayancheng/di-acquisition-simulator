# CLAUDE.md — DI Acquisition Economics Simulator

## Project purpose

Interview prep artifact for a Direct Investing acquisition-strategy role. The JD emphasises:
(a) CAC-to-LTV optimisation across channels/segments, (b) P&L ownership and forecasting,
(c) breaking strategic problems into parts, (d) deep-dive analytics, (e) connecting tactics to strategy.

The simulator is a working demo that makes those five capabilities tangible. Walk the interviewer
through: raw data → retention → LTV → LTV:CAC → budget simulator → strategic readout.

## Current state (as of 2026-05-27)

The interactive simulator is **complete and running**. All 14 planned tasks are done and committed
to `main`. Start the app with:

```bash
source .venv/bin/activate
./scripts/build_all.sh      # generates channels.json + readout.md (~30s)
cd app/client && npm run dev
# open http://localhost:5173
```

## The demo story (baked into the data)

These are the live economics from `app/client/src/data/channels.json`:

| Channel     | CAC   | LTV    | LTV:CAC | Payback | Verdict |
|-------------|-------|--------|---------|---------|---------|
| paid_search | $281  | $347   | 1.23x   | 13 mo   | **CUT** |
| referral    | $97   | $1,592 | 16.50x  | 2 mo    | SCALE   |
| branch      | $524  | $3,028 | 5.78x   | 5 mo    | SCALE   |
| affiliate   | $213  | $498   | 2.34x   | 7 mo    | **HOLD**|
| organic     | $35   | $741   | 20.93x  | 1 mo    | SCALE   |

**The hook:** Default allocation puts 40% ($2M) into paid_search (CUT, 1.23x). Drag that slider to 0
and the blended LTV:CAC jumps visibly. That's the demo moment.

**The closing question to leadership:** "We're optimising blended CAC, but HNW clients dominate LTV
math. What's the CAC to acquire a HNW client specifically through branch vs referral? That number
would let us optimise per segment, not just in aggregate."

## Tech stack (important gotchas)

- **Python 3.13** (not 3.11 — not installed on this machine)
- **Tailwind v4** — no `tailwind.config.js`; uses `@import "tailwindcss"` in CSS and
  `@tailwindcss/vite` plugin in `vite.config.js`. Typography via `@plugin "@tailwindcss/typography"`.
- **Recharts v3**, React 18, Vite 8
- **lifelines is NOT installed** — retention uses simple cohort math, not KM survival curves
- All simulator math runs **client-side** from static `channels.json` — no backend at demo time
- `build_artifacts.py` now calls `write_readout(econ)` directly — running it alone is sufficient;
  `readout.py` can still be run standalone but is redundant

## Key files

```
python/constants.py          # ALL tunable params live here (channels, CAC, churn, revenue)
python/build_artifacts.py    # Single entry: generates data → economics → channels.json + readout.md
app/client/src/data/
  channels.json              # Pre-computed — what the React app reads
  readout.md                 # Auto-generated strategic 1-pager
app/client/src/lib/
  simulator.js               # runSimulation(), normalizeAllocation() — pure client-side math
  constants.js               # COLORS, VERDICT_THRESHOLDS (must stay in sync with python/constants.py)
docs/superpowers/plans/
  2026-05-26-di-acquisition-economics-simulator.md   # Original 14-task plan (for reference)
```

## Tests

```bash
source .venv/bin/activate && pytest -v
# 14 passed: generate_data (5) + retention (3) + ltv (3) + economics (3)
```

---

## Next task: Executive deck

Build a polished slide deck that a candidate could walk through in a 20-minute interview slot.
The deck should tell the same story as the simulator but in a static, shareable format.

### Narrative arc (5–7 slides)

1. **The reframe** — Not "how many clients did we acquire?" but "which acquisition dollars compound
   into net-asset growth?" One slide, one sentence, sets the lens.

2. **The data** — What we're working with: 5,000 synthetic clients across 5 channels × 4 segments,
   24 acquisition months, 36-month LTV horizon. One sentence on why synthetic: no real client data,
   but the signal is real.

3. **Retention divergence** — The retention chart (branch/referral hold above 80% at month 36;
   paid_search collapses below 30% by month 12). This is the root cause of everything downstream.

4. **The economics table** — CAC / LTV / LTV:CAC / payback per channel. Paid search CUT at 1.23x.
   Organic SCALE at 20.93x. Branch SCALE at 5.78x but $524 CAC — operationally slower to scale.

5. **The budget simulator** — Screenshot or embedded visual of the simulator. Show the before/after:
   default allocation (40% to paid_search) vs. optimised (shift to referral + organic + branch).
   Quantify the lift in blended LTV:CAC and 12-mo P&L.

6. **Strategic recommendation** — SCALE / HOLD / CUT table + the CAC-to-LTV reallocation thesis.
   One clear ask: "Shift $1M from paid_search to referral and branch; project $X lift in net-asset
   growth over 36 months."

7. **The open question** — Segment-level CAC (the question to leadership). Shows analytical
   intellectual honesty — you know where the model is incomplete.

### Format options to consider

- **Option A: Reveal.js / MDX Deck** — HTML slides, exportable to PDF, hostable as a static site.
  Can embed live Recharts snapshots or SVG exports. Fits the existing Vite/React stack.
- **Option B: Plain HTML + Tailwind** — Single-page printable deck, no framework overhead.
  Easiest to share as a PDF.
- **Option C: Google Slides / Canva export** — Fastest to produce visually polished slides if you
  have those tools available.

Recommended: Option A or B — keeps everything in the repo, shareable as a URL or PDF.

### Data to pull for the deck

All numbers are in `app/client/src/data/channels.json`. No need to re-run Python unless
`constants.py` is changed.

### Scope

- Static deck only — no new interactivity
- 5–7 slides max (interview attention span)
- Must export cleanly to PDF for email attachment
- Tailwind styling, consistent with the simulator's slate palette
