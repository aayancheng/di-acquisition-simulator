"""Auto-generates a strategic 1-pager from channel economics."""
from pathlib import Path

OUT_PATH = Path("app/client/src/data/readout.md")


def generate_md(econ: dict) -> str:
    """Return the strategic readout as a markdown string given pre-computed economics."""
    ranked = sorted(econ.items(), key=lambda kv: kv[1]["ltv_cac"], reverse=True)
    top_id, top = ranked[0]
    worst_id, worst = ranked[-1]

    return f"""# Strategic Readout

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


def write_readout(econ: dict) -> None:
    """Write the strategic readout markdown to the standard output path."""
    md = generate_md(econ)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(md)
    print(f"Wrote {OUT_PATH}")


def main():
    """Standalone entry point: re-runs the full pipeline and writes readout.md."""
    from python.generate_data import generate_acquisitions, generate_activity
    from python.economics import compute_channel_economics

    acq = generate_acquisitions()
    act = generate_activity(acq)
    econ = compute_channel_economics(acq, act)
    write_readout(econ)


if __name__ == "__main__":
    main()
