# Candidate-Ready Demo Kit — Candidate

Status: **Candidate** — all demonstration content in this kit runs on
**SYNTHETIC** data. Nothing here is production evidence, and no real
personal or commercial data is used or displayed.

## Contents

| File | Purpose |
| --- | --- |
| `run_demo.sh` | Primary executable script: guards production, runs the pinned tour, verifies the expected transcript, cleans up. |
| `expected-tour.txt` | Pinned expected output of the demo tour (seed 42, fixed clock). |
| `data/scenarios/demo/tour.json` (repo root) | Pinned synthetic scenario: seed, clock, tenant and step list. |
| `presentation-checklist.md` | Presentation checklist for demonstrating the kit. |

## Running the demo

From a clean checkout of the repository root:

```
bash docs/demo/run_demo.sh
```

The script exits 0 when the tour runs, matches the pinned expected
transcript, resets demo state and removes its scratch files. It exits
non-zero when the start guard refuses (production configuration) or when
the output deviates from the pinned transcript.

## Expected output

The full pinned transcript is `expected-tour.txt`. It covers, in order:

1. ALLOW (SYNTHETIC-stamped)
2. HOLD
3. ESCALATE with a second-reviewer override
4. ABSTAIN
5. Quarantine
6. Tenant-scope report
7. Passport, offline-verifiable

## Cleanup steps

The script performs cleanup itself (`reset_demo()` plus scratch-file
removal). If a run was interrupted, clean up manually:

1. Run `.venv/bin/python -c "from tools.demo.tour import reset_demo; reset_demo()"`.
2. Remove `/tmp/ctc-demo-tour.txt` and `/tmp/ctc-demo-diff.txt` if present.
3. Confirm `git status --porcelain` is empty on a clean tree.
