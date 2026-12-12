# Operational Runbook

Status: operational documentation for the Evidence-Grounded Control
Tower. Data shown at runtime is SYNTHETIC unless a production data
source is configured and labeled; the service is advisory and is not a
filing or declaration system.

## Startup

Local development tree:

1. Install the pinned toolchain: `uv sync --extra dev` (Python 3.14).
2. Verify the tree: `.venv/bin/python -m tools.gate run quick`.
3. Start the advisory service with the project entry point (see
   `deploy/` for the container bundle and `render.yaml` for the hosted
   placeholder service).

Hosted placeholder (Render): the service runs the minimal static
build described in `render.yaml`; the live links in the README Operational
Surface section point at it. No production workload runs there.

## Health checks

| Check | Command / URL | Healthy |
| --- | --- | --- |
| Service health | `GET /api/v1/health` | 200 with health payload |
| API docs | `GET /redoc` | ReDoc page renders |
| Local gates | `.venv/bin/python -m tools.gate run quick` | every gate exit 0 |
| Full suite | `.venv/bin/pytest -n 4 -q` | all tests pass |
| Demo tour | `bash docs/demo/run_demo.sh` | exit 0, transcript matches pinned output |

Runbook procedures for deeper drills live under `docs/runbook/`:
start/stop, deployment rollback, key rotation, crypto-erasure, restore,
second-host exit, freeze/lift, canary objectives, incident checklist,
limits and budgets.

## Common recovery

1. **Gate failure on push** — the pre-push hook prints the failing
   gate and its exit code. Reproduce with
   `.venv/bin/python -m tools.gate.gates.<name>`, fix, re-run.
2. **Red CI on main after a merge** — download the gate-logs artifact,
   read the failing gate's JSON, reproduce locally with `CI=true`,
   apply a minimal `[PNN-FIX]` commit, push, watch until green.
3. **Stale stamp / tree-hash mismatch (audit or claims gate)** — rerun
   the restamp recipe from `references/phase-end-pitfalls.md`; never
   hand-edit the markdown reports.
4. **Docker restore or integration gate timeout** — prune stale
   containers, pre-pull `postgres:18`, retry once before diagnosing.
5. **Interrupted phase session** — follow the interruption-recovery
   procedure: read the phase ledger, check `docs/state/STATE.json`,
   verify the dirty tree, resume at the earliest task without a DONE line.

## Limits

- Advisory output with SYNTHETIC demonstration data; no real customs
  data is processed in the default configuration.
- Dashboard metrics are advisory readings with a 300-second freshness
  threshold; stale entries render with a stale flag, never silently.
- The start guard refuses demo mode when `CTC_ENV=production`.
- Budget envelopes and per-case limits are enforced and reported by the
  K15-design budget layer; scores and resilience indexes are estimates,
  not measurements.

## Escalation

1. Line one: the operator on duty reproduces with the health checks
   above and the relevant `docs/runbook/RB-*` procedure.
2. Second line: file a defect record under `docs/defects/` with the
   reproduction, symptom and cause; open a STOP report
   (`docs/phase-reports/Pxx-STOP-k.md`) when a directive rule blocks
   the fix.
3. Owner decision: anything touching protected paths
   (`directive.txt`, `docs/decisions/run-parameters.md`,
   `docs/state/STATE.json`), scope fences or frozen code needs an owner
   decision recorded in the phase report.

### Local test execution note
On developer hosts the unit gate must be run with -n0 (serial) because cold-cache repository scans and ephemeral Postgres containers can exceed 30 s under parallel load. The CI environment remains parallel.
