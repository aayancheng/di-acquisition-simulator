#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source .venv/bin/activate
echo "Building data artifacts and readout..."
python -m python.build_artifacts
echo ""
echo "✓ Artifacts built."
echo "  Next: cd app/client && npm run dev"
echo "  Then open: http://localhost:5173"
