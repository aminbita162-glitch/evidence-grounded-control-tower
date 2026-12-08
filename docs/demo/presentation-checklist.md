# Demo Presentation Checklist — Candidate

Status: **Candidate** — every item below runs on SYNTHETIC data.

## Before the demo

- [ ] Clean checkout; `git status --porcelain` is empty.
- [ ] Virtual environment present (`.venv/bin/python` exists).
- [ ] `CTC_ENV` is not set to `production` (start guard must allow demo mode).
- [ ] Pinned scenario present: `data/scenarios/demo/tour.json` (seed 42).
- [ ] Live demo links reachable (README section 12): service, health, ReDoc.

## During the demo

- [ ] Run the tour: `bash docs/demo/run_demo.sh` — exits 0.
- [ ] Point out the SYNTHETIC stamps and the Candidate label.
- [ ] Walk the seven steps: ALLOW, HOLD, ESCALATE override, ABSTAIN,
      quarantine, tenant-scope report, offline-verifiable Passport.
- [ ] Show the operational dashboard view (`views/dashboard.py`) and the
      agent observatory for the Merkle inclusion proofs.
- [ ] State the limits honestly: synthetic data, stub reason codes,
      freshness threshold of 300 seconds on dashboard metrics.

## After the demo

- [ ] Cleanup confirmed: demo state reset, scratch files removed.
- [ ] No new files on the tree (`git status --porcelain` empty).
- [ ] Any audience questions on limits recorded for follow-up.
