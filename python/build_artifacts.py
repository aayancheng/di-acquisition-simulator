"""Entry point: generates data, computes economics, writes channels.json + readout.md."""
import json
from pathlib import Path
from python.generate_data import generate_acquisitions, generate_activity
from python.economics import compute_channel_economics
from python.readout import write_readout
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

    print("Generating strategic readout...")
    write_readout(econ)


if __name__ == "__main__":
    main()
