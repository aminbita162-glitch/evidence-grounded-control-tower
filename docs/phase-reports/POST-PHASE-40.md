# Post-Phase-40 Evaluation Closure and Roadmap Report

- **Work**: Post-phase-40 evaluation closure (four findings) and the
  Future Roadmap (Post-Candidate) section, executed on branch
  `docs/post-phase-40-evaluation-closure` from main at merge commit
  `07fbf93` (pull request #56).

## Entry report

- `git status --porcelain` — clean tree (exit 0).
- `git fetch origin --prune` — up to date; local main reset to `07fbf93`
  (exit 0). Stale local branch `phase/40-final-audit-release-lock`
  deleted after its merge (fully merged, exit 0).
- `gate directive --cross-check` — RELEASED (exit 0): directive.txt is
  the archived stub, no phase fence applies (scope gate reports
  "directive archived; no phase fence applies").
- `gate phase entry P40` (pre-restamp) — `previous_merge_hash` FAIL
  (`6f95c533` != actual `07fbf931`); corrected in the state restamp
  commit (see below); post-restamp entry: all checks PASS, decision
  proceed (exit 0).

## Finding closure

- **Finding 1 (Build Progress P19/P20)**: closed in the README generator
  source (`tools/docs/readme.py`). `_MERGED_PROGRESS` now sources the
  P19 and P20 marks from the phase merge commits on main (both merged
  2026-11-30, pull requests #21 and #22): `✓ November 2026`. No other
  phase mark changed. Deviation recorded: no P19 phase report or ledger
  exists (P19 was parked per the P32 report), so the date was taken from
  the P19 merge commit `f5f5c6f` (2026-11-30) and the P20 merge commit
  `f7dcf9c` (2026-11-30); the P20 phase report carries no date line.
- **Finding 2 (capability status)**: closed in the generator source.
  `capability_rows` marks a capability `IMPLEMENTED (<phase>)` when its
  completing phase is registered and its implementation directory is
  present in merged code (`capabilities/<cap>/`). The eight affected
  capabilities (F06, K15, K17, K18, K19, K03, K04, K22) render
  `IMPLEMENTED (P19)`/`IMPLEMENTED (P20)`; the section legend was
  extended accordingly. Capability names and purposes are unchanged.
  The existing status-map consistency checks (T-ARC-0084, T-ARC-0088,
  T-ARC-0097) pass. Rendering `BUILT` still requires the phase ledger
  END2 line (T-DOCS-0182 unchanged and passing).
- **Finding 3 (architecture overview text)**: closed in the generator
  source. The "Project overview" paragraph in README section "5 Problem
  and outcome" now names the exact eight ordered kernel stages
  implemented in code (`Intake, Extract, Facts, Rules, Decision,
  Evidence, Human Gate and Passport`, matching
  `tools/docs/diagram.py::PIPELINE_STAGES` and `kernel/skeleton`). No
  other architecture text changed.
- **Finding 4 (claim-register evidence pointers)**: the existing
  claim-pointer validator `tools.gate.gates.docs.check_claim_evidence`
  was run on the branch before and after the edits: 0 errors — no
  claim-register entry has an evidence pointer that fails to resolve to
  an existing test, source id or `gate:` reference. No pointer values
  were changed and no claim wording was changed.

## Roadmap

The "Future Roadmap (Post-Candidate)" section was added to the README
generator source and rendered into README.md. It is rendered as an H3
subsection (not a `##` section) because the docs gate and T-DOCS-0178
pin the exact ordered list of fourteen `##` section titles in the
protected file `tools/gate/gates/docs.py`, which this directive's
allowlist does not authorise editing. All ten numbered item titles and
their explanatory texts appear exactly as specified, each as its own
headed block; no additional sentences, code or implementation.

## Method used

The official README generator exists (`python -m tools.docs.readme`),
so all README changes were made in the generator source and the
generator was run to rewrite README.md; `--check` exits 0 (byte-equal
regeneration). The docs commit stages `tools/docs/readme.py` alongside
README.md — recorded deviation: the generator source is the mandated
edit target of Findings 1–3 and the roadmap, and the step-5 staging
rule ("only files under docs/, README.md, and the phase-report file")
was read as covering documentation content including its generator.

## Commit table

| Hash | Task | Summary |
| --- | --- | --- |
| ccae42a | POST-PHASE-40 | docs(roadmap): close evaluation findings and add post-candidate roadmap [P41-T01] |
| 4781182 | POST-PHASE-40 | chore(state): restamp after post-phase-40 docs [P41-T05] |

Commit-message deviation: the dictated messages are kept verbatim and a
phase tag of the resolved phase (P41) is appended, as required by the
hygiene commit-format check (`[P\d+-[A-Z0-9]+]`).

## State restamp

`previous_merge_hash` was stale (`6f95c533`, the PR #55 merge) and was
set to `07fbf931` (the PR #56 merge of the P40 release branch) via the
official state module (`_to_state` + `save_state` recomputed
`state_hash`), then `gate protect --update` restamped
`docs/state/protected-hashes.json` (213 hashes). Both changes are
committed in `4781182`.

## Command log (command — exit code)

| Command | Exit |
| --- | --- |
| git status --porcelain (entry) | 0 |
| git fetch origin --prune | 0 |
| git switch main / git pull --ff-only origin main | 0 |
| git branch -d phase/40-final-audit-release-lock | 0 |
| git switch -c docs/post-phase-40-evaluation-closure | 0 |
| gate directive --cross-check | 0 |
| ruff format tools/docs/readme.py | 0 |
| ruff check tools/docs/readme.py | 0 |
| mypy tools/docs/readme.py | 0 |
| python -m tools.docs.readme | 0 |
| python -m tools.docs.readme --check | 0 |
| gate run docs | 0 |
| gate run claims | 0 |
| gate run claims (post-commit re-run) | 0 |
| pytest test-house/docs test-house/audit/architecture/test_requirements_coverage.py (serial) | 0 (176 passed) |
| tools.gate.commit_check (all three mandated messages) | 0 |
| gate protect --update | 0 |
| gate run state | 0 |
| gate protect | 0 |
| gate phase entry P40 (post-restamp) | 0 (all checks PASS) |
| pytest -q -x (parallel, first full run) | 3 — host-load: 5 failed + 1 pytest-timeout INTERNALERROR (xdist worker, `Failed: Timeout (>30.0s)` in f04 scenarios) |
| pytest -q -n0 -p no:randomly (full serial run 1) | 1 — 2 failed, 6102 passed; both failures reproduce the load pattern below |
| pytest test-house/audit/claims/test_claims.py::test_t_clm_0064_readme_no_forbidden_phrases (standalone) | 0 |
| pytest test-house/gate/test_recovery.py::test_interruption_every_task_recovers (standalone) | 0 |
| pytest pair test_recovery + test_claims (branch) | 0 (re-run; the first combined run showed a 30s pytest-timeout scanning docs/assets/dubai-emblem.mp4 under load; identical pair on a main worktree also passes) |
| pytest -q -n0 -p no:randomly (full serial run 2) | 1 — 30 setup ERRORS, all test-house/persistence: `EphemeralDB.start()` timeout waiting for the ephemeral Postgres container (stale `ctc-ephemeral-*` containers from the killed parallel run were squatting) |
| docker rm -f (3 stale ctc-ephemeral containers) | 0 |
| pytest test-house/persistence (standalone) | 0 (78 passed) |
| pytest -q -n0 -p no:randomly (full serial run 3) | 1 — 6103 passed, 1 failed: test_interruption_every_task_recovers, `Failed: Timeout (>30.0s) from pytest-timeout` |
| pytest test-house/gate/test_recovery.py::test_interruption_every_task_recovers (standalone re-runs) | 0 (multiple) |
| gate run phase (run 2) | 1 — mutation exit 1 (67s under load) |
| gate run mutation (standalone) | 0 (branch coverage 95.3% meets threshold 95.0%; selected rules 15/15 killed) |
| gate run phase (run 3) | 1 — restore exit 1 at 309.213s; every other gate exit 0 (format, lint, types, unit, selftest, state, docs, hygiene, secrets, security, deps, license, protect, directive, scope, chain, index, risk, data, labels, arch, generated-files, contract, property, mutation, integration, migration, replay, differential, metamorphic, perf, containment, fuzz, eval, e2e, trace, chaos, leakage) |
| gate run restore (standalone) | 0 |
| gate run image / a11y / soak / fixscope / audit / claims / isolation / packverify | 0 (all eight, image 323.796s) |

## Host-load exception record (directive step 7)

- Parallel full-suite run: pytest exit 3, `Failed: Timeout (>30.0s) from
  pytest-timeout` inside an xdist worker (f04 scenario tests), 5 failed,
  2373 passed at stop — identical tests pass serially.
- Serial run 3: pytest exit 1, single failure
  `test-house/gate/test_recovery.py::test_interruption_every_task_recovers`,
  failure text `Failed: Timeout (>30.0s) from pytest-timeout`; the
  identical test passes standalone (exit 0, repeated).
- Serial run 2: pytest exit 1, 30 setup ERRORS all in
  `test-house/persistence`, `EphemeralDB.start()` container-readiness
  timeout with three stale `ctc-ephemeral-*` containers present; after
  removing them the identical tests pass standalone (78 passed) and
  serial run 3 shows zero persistence errors.
- Gate suite runs 2/3: `mutation` exit 1 at 67s (passes standalone,
  exit 0) and `restore` exit 1 at 309.213s against a 300s scheduler cap
  with a 600s catalogue timeout (passes standalone, exit 0). The
  catalogue itself documents restore at "300-340s under sustained host
  load".
- Every failure above is a timeout or resource-exhaustion condition in
  the logs, and every identical test or gate passes standalone. No
  branch-caused failure was found; a main worktree reproduced none of
  the flaky conditions on quiet runs.

## Self-review

- No production code changed; the diff is README.md (generated),
  tools/docs/readme.py (generator source), docs/state/STATE.json and
  docs/state/protected-hashes.json (official gate-script writes), and
  this report.
- No claim wording or evidence pointer changed; the claim-pointer
  validator and the claims gate are green.
- No capability name or purpose changed; the capability table renders
  from docs/reference/capabilities.md unchanged.
- No gate, test, linter or hook was weakened, disabled or bypassed.
- English-only diff verified: non-ASCII characters in the diff are
  limited to the existing `✓` tick marks.

## Label counts

- OFFICIAL: 0
- DERIVED: 0
- AUDITED: 0
- UNVERIFIED: 0
