# P32 STOP 2

## Phase and task

P32 Release. Task P32-T01 Version and changelog, branch `phase/32-release`, before any T01 change. The branch holds `c15f682` (`[P32-PREP]`) and `be66b72` (`[P32-FIX]`). No P32 task has a DONE line.

## Entry Verification Report

- Phase: P32.
- Directive hash: `2898599877f702b2db0f12db2165c2aad5de5006fdbef1f4900e79fa4a9d7157` (equals STATE.json `directive_hash` and the first line of `docs/decisions/run-parameters.md`).
- Previous merge hash: `e8013f8f60f3832b8d33bcf4a10a5ea8257d4974` (pull request 34, two parents). The P31 merge is `aff24e0ad60b9c0693ab2f07d89af46267a5ea0c`.
- Main CI on `e8013f8`: success (run 47729562585).
- First `gate phase entry P32` after the preparatory commit: exit 1, `previous_merge_hash` FAIL (STATE.json held `aff24e0`, the last merge on main is `e8013f8`). Commit `be66b72` sets `previous_merge_hash` to `e8013f8` through `_to_state` and `save_state` and updates the STATE.json protected hash. After it: `gate phase entry P32` exit 0; directive_hash, state_consistency, merge_proof, clean_tree, previous_merge_hash, awaiting_merge_cleared and dependencies all PASS; decision proceed.
- `gate directive --cross-check`: exit 0, `no violation of the listed rules`.
- `gate chain verify`: exit 0.
- PARKED phases named by the run parameters: P19 (no ledger, no phase report), P20 (ledger without END2).
- A prior P32 run stopped at T01 (`P32-STOP-1`, hard-coded version in `api/`). The owner resolved it on main with pull request 34. That run's local branch is kept unchanged as `phase/32-release-stop-1`; it was not pushed.
- Decision: proceed.

## Preparatory commit

`c15f682 chore(gate): register Phase 32 [P32-PREP]` appends the owner-given `[phase.P32]` block to `tools/gate/phases.toml` and the five owner-given lines to `docs/decisions/run-parameters.md`. The gates required these companion changes in the same commit: the protected hashes of both files and of `tools/gate/fixtures/docs_clean/README.md`, a `P32 | Release | ☐` row in that fixture README and in the generated `README.md`, and the phase count in `test-house/gate/test_phase.py::test_phases_table_loads`. With them `gate run quick`, `protect`, `docs` and `selftest` exit 0.

## Condition

P32-T04 Binding: "the production tree hash of the candidate must equal the stamp in the P29 and P30 reports (otherwise STOP: the candidate differs from the audited code)". P32-T03: a failure is fixed only in an allowed path, otherwise STOP. Part 1 §7.1 (action outside the phase allowlist) and §3.5.

## What happened

P32-T01 requires the version 1.0.0 in `pyproject.toml`. The lock file records the root package version (`uv.lock:34-35`, `name = "amincustoms-control-tower"`, `version = "0.0.0"`), so `uv lock` must change `uv.lock`. `uv.lock` is a production file of the tree hash (`tools/audit/__init__.py:71-74`).

`tools/audit/__init__.py:143-161` (`_uv_lock_normalized`) is meant to strip the root package version before hashing ("The release version bump of P32 changes the version field, so we strip it"). It matches only a package name that contains `evidence-grounded-control-tower` (line 154). The project name is `amincustoms-control-tower` (`pyproject.toml:2`), so the normalizer strips nothing and the version bump changes the tree hash.

Simulation in a `git archive HEAD` export with only `pyproject.toml` set to 1.0.0 and `uv lock --offline` run (one changed line, `uv.lock:35`):

- Tree hash: `9fb6f6d8558f47562ad6b35a4c940b86471eb55ee7ff6e19394c5355657ecddb`; stamp in the P29 and P30 reports, `claims/register.json` and `docs/security.md`: `9ed9bcb7c3bcd06a31e7ca9158220af3b3de3ae5e1b563d053252ec53b5ff91d`.
- `python -m tools.gate.gates.audit`: exit 1, `tree-hash stamp 9ed9bcb7c3bcd06a… differs from current 9fb6f6d8558f4756…`.
- `python -m tools.gate.gates.claims`: exit 1, same message.

So T01 cannot be committed with green gates unless the stamps change, and new stamps would bind the release to a tree that differs from the audited one, which T04 defines as a STOP. Leaving `uv.lock` at 0.0.0 is not a green path: the lock would no longer match `pyproject.toml`, and the CI steps `uv run ...` re-lock it. The only fix that keeps the binding meaningful is a change to `tools/audit/__init__.py`. That file lies outside the P32 Files lists and the field 4 "May create" list ("Code is frozen as in P31"), although the scope gate exempts `tools/`.

## Attempts

None. Part 1 §7.3 does not apply. The task block defines this case as a STOP, and the fix is outside the allowlist.

## Evidence

- `grep -n -A1 'name = "amincustoms-control-tower"' uv.lock`: lines 34-35.
- `sed -n 143,161p tools/audit/__init__.py`: the normalizer name test on line 154.
- `compute_tree_hash` on HEAD: `9ed9bcb7…`, equal to all stamps.
- The export simulation above: `uv lock --offline` exit 0 ("Updated amincustoms-control-tower v0.0.0 -> v1.0.0"); `audit` exit 1; `claims` exit 1.

## Decision needed

Choose one of the following.

1. Authorize, by decision, a fix of `tools/audit/__init__.py::_uv_lock_normalized` that removes only the root package `version` line of `amincustoms-control-tower`, with a regression test, plus the stamps recomputed under the corrected definition in `docs/audits/security-audit-register.json`, `docs/audits/security-audit.md`, `docs/audits/architecture-conformance.md`, `docs/audits/claims-audit.md`, `claims/register.json` and `docs/security.md`. Then resume at P32-T01.
2. Make the same change on main as an owner maintenance change before resuming. P32-T01 then changes only the stripped version line, and the tree hash stays equal to the stamps.
3. Authorize restamping the same six files at T01 without a normalizer fix. The release record then states that the candidate differs from the audited tree in `uv.lock:35`.
4. Release without P32. Leave the phase PARKED with this report.

## Consequences

- Options 1 and 2: the stamp of the audited commit `e8013f8` and the stamp of the candidate are computed with the same corrected definition. A change to any other production file still fails the binding. Both options change an audit tool that the P29 and P30 reports did not cover in its corrected form.
- Option 3: the binding check passes against stamps that were not produced by the P29 and P30 audits, so RSK-J-10 (release differs from audited code) has a weaker control.
- Option 4: no release candidate.

## Untouched

No P32 task file was changed. `pyproject.toml`, `uv.lock`, `CHANGELOG.md`, `NOTICE`, `tools/audit/`, `docs/audits/`, `claims/` and `directive.txt` are unchanged. The owner's cleanup items (the P19 and P20 ticks, STATE.json for the highest completed phase, the day-date normalization, the CI note) were not started: they depend on a completed, green Phase 32. `docs/reference/test-index.md` on main is stale by one test (T-API-0073 of pull request 34); the unit gate regenerates it in every run, and the regenerated file was restored because it lies outside the P32 scope paths. Nothing was pushed, and no pull request was opened.

## Resolution

The owner decided option 1 and authorized the continuation of P32. The
normalizer now matches the project name `amincustoms-control-tower`, with
regression test T-SAU-0251 (0a654d3); the stamps of the six files were
recomputed under the corrected definition on the unchanged production tree.
After the version bump of P32-T01 the tree hash stayed equal to the stamps,
and the binding check of P32-T04 holds. This STOP is closed.
