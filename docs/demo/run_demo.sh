#!/bin/sh
# Primary demo script — Candidate-Ready Demo Kit (P39-T02).
#
# Runs the pinned SYNTHETIC demo tour from data/scenarios/demo/tour.json,
# verifies the output against the pinned expected transcript, and resets
# the demo state afterwards. All data is SYNTHETIC; the kit is labeled
# Candidate.
#
# Usage: bash docs/demo/run_demo.sh   (from the repo root)

set -eu

cd "$(dirname "$0")/../.."

PYTHON=.venv/bin/python
if [ ! -x "$PYTHON" ]; then
    echo "error: $PYTHON not found; run from the repo root with the venv in place" >&2
    exit 2
fi

# Start guard: refuse demo mode in production configuration.
if ! "$PYTHON" -c "import sys; from tools.demo.tour import check_start_guard; sys.exit(0 if check_start_guard() else 1)"; then
    echo "error: start guard refuses demo mode (CTC_ENV=production)" >&2
    exit 1
fi

# Read the pinned seed from the scenario file.
SEED=$("$PYTHON" -c "import json; print(json.load(open('data/scenarios/demo/tour.json'))['seed'])")
echo "== Candidate demo tour (seed=$SEED) =="

# Run the tour and compare with the pinned expected output.
"$PYTHON" - "$SEED" > /tmp/ctc-demo-tour.txt <<'PY'
import sys

from tools.demo.tour import run_tour

sys.stdout.write(run_tour(int(sys.argv[1])) + "\n")
PY

if diff -u docs/demo/expected-tour.txt /tmp/ctc-demo-tour.txt > /tmp/ctc-demo-diff.txt; then
    cat /tmp/ctc-demo-tour.txt
    echo "== Tour matches the pinned expected output =="
else
    echo "error: tour output differs from docs/demo/expected-tour.txt" >&2
    cat /tmp/ctc-demo-diff.txt >&2
    rm -f /tmp/ctc-demo-tour.txt /tmp/ctc-demo-diff.txt
    exit 1
fi

# Cleanup: reset demo state and remove scratch files.
"$PYTHON" -c "from tools.demo.tour import reset_demo; print(reset_demo())"
rm -f /tmp/ctc-demo-tour.txt /tmp/ctc-demo-diff.txt
echo "== Cleanup complete =="
