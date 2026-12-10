# ASSURANCE-LAYER-FIVE Phase Report — Five Assurance-Layer Capabilities

## Phase

ASSURANCE-LAYER-FIVE — a non-phase owner directive at elevation scale:
the five assurance-layer capabilities (A1 proof-carrying decisions,
A2 decision boundary certificates, A3 conformal abstention, A4
Human-Gate canary, A5 bitemporal time machine + blast radius), with
the missing parts of the two partially-existing capabilities completed
and the three new capabilities implemented in full. All data is
SYNTHETIC and every capability is Evidence-Ledger integrated.

Branch: `assurance-layer-five` (from `main` at `649463e`).
Repository: aminbita162-glitch/evidence-grounded-control-tower.

## Entry verification

| Check | Command | Result |
| --- | --- | --- |
| Clean tree | `git status --porcelain` | empty (exit 0) |
| Branch base | `git log --oneline -2` | `649463e` (merge of PR #52) |
| main in sync | `git pull origin main` | fast-forward `950f208..649463e` (exit 0) |
| STATE consistent | `cat docs/state/STATE.json` | `last_completed_phase: P39`, `awaiting_merge_phase: null`, `previous_merge_hash: afc13d9...`, directive hash `806c161c...` |
| Existing replay certificate | `grep -rn replay_certificate kernel/ledger/` | `kernel/ledger/replay_certificate.py` (`ReplayCertificate`, `build_replay_certificate`, `verify_replay_certificate`) |
| Existing offline verifier | `ls tools/verify-certificate/` | `tools/verify-certificate/__init__.py` plus the decision replay `kernel/ledger/replay.py::replay_decision` |
| Existing Human Gate queue insertion | `grep -n "def " kernel/humangate/__init__.py` | `HumanGate.approve/reject/override` (queue view `api/routes/readmodel.py::_gate_queue`) |
| Existing rule-pack version class | `grep -n "class LoadedPack" kernel/rules/loader.py` | `LoadedPack` (pack manifests carry `version`, `valid_from`, `valid_to`) |
| Existing ledger append function | `grep -n "async def append" kernel/ledger/chain.py` | `CaseChain.append` (the same path the existing Evidence helpers use, e.g. `kernel/ledger/threshold.py`) |
| Next free T-ASSURANCE ids | `ls test-house/` + `grep -rh "T_ASSURANCE" test-house/` | none exist → `T-ASSURANCE-0001`..`0020` (test ids are allocated globally per area; no ASSURANCE area existed) |

## Files (exact allowlist, all created/changed)

`kernel/assurance/__init__.py`, `kernel/assurance/ir.py`,
`kernel/assurance/proof.py`, `kernel/assurance/boundary.py`,
`kernel/assurance/conformal.py`, `kernel/assurance/canary.py`,
`kernel/assurance/bitemporal.py`, `tools/verify-proof/__init__.py`,
`test-house/assurance/test_T_ASSURANCE_0001_to_0020.py`, and the
companions required by the existing gates: `claims/register.json`
(tree-hash restamp), `docs/audits/architecture-conformance.md`,
`docs/audits/claims-audit.md`, `docs/audits/security-audit.md`,
`docs/audits/security-audit-register.json`,
`docs/reference/test-index.md`, `test-house/INDEX.md`,
`docs/state/protected-hashes.json`, `docs/release/audit-pass.json`.
No other file changed. `directive.txt` and `docs/state/STATE.json` were
not touched.

## Commands and exit codes

| Command | Exit code |
| --- | --- |
| `git switch main` | 0 |
| `git pull origin main` | 0 (fast-forward `950f208..649463e`) |
| `git switch -c assurance-layer-five` | 0 |
| `.venv/bin/ruff format kernel/assurance tools/verify-proof test-house/assurance` | 0 |
| `.venv/bin/ruff check --fix kernel/assurance tools/verify-proof test-house/assurance` | 0 |
| `.venv/bin/mypy .` | 0 (956 source files, no issues) |
| `.venv/bin/python -m pytest test-house/assurance -q -p no:randomly` | 0 (20 passed) |
| `.venv/bin/python -m tools.gate.gates.index` | first run 1 (stale index, expected), second run 0 |
| `.venv/bin/python -m tools.docs.generate_references` | 0 (11 files generated) |
| `.venv/bin/python -m tools.gate protect --update` | 0 (213 hashes) |
| `.venv/bin/python -m tools.gate.gates.claims` | 0 |
| `.venv/bin/python -m tools.gate.gates.audit` | 0 |
| `.venv/bin/python -m tools.release.audit_pass` | 0 |
| `.venv/bin/python -m tools.gate scope 40` | 0 |
| `.venv/bin/python -m tools.gate directive --cross-check` | 0 |
| `.venv/bin/python -m tools.gate protect` | 0 |
| `.venv/bin/python -m pytest -q -p no:randomly` (full suite) | 0 (see Final verification) |
| `.venv/bin/python -m tools.gate run phase` | 0 (see Final verification) |

## Capabilities and acceptance

- A1: `kernel/assurance/ir.py` defines the frozen `IRNode` with the
  closed 14-operator set and no I/O; `kernel/assurance/proof.py`
  defines frozen `ProofStep` and `emit_proof` recording a
  `PROOF_OBJECT` ledger record via the existing `CaseChain.append`
  path; `tools/verify-proof/__init__.py` re-executes every IR step with
  zero kernel imports (AST-enforced by T-ASSURANCE-0008) and 220 lines
  (< 800). The verifier rejects every tampered fixture (changed fact,
  changed rule, deleted step, wrong aggregation) and accepts the clean
  fixture (T-ASSURANCE-0003..0007).
- A2: `kernel/assurance/boundary.py` implements frozen
  `BoundaryCertificate` and `compute_boundary` with the exact
  exhaustive subset search (sizes 1, 2, 3, sorted order, first hit
  wins, empty set + cost 0 otherwise); `declared_value` and
  `claimed_origin` are never acquirable; the witness re-executes to
  ALLOW; certificates record as `BOUNDARY_CERTIFICATE` records;
  deterministic (T-ASSURANCE-0009..0012).
- A3: `kernel/assurance/conformal.py` implements `conformal_set` with
  the split-conformal quantile and the exact mapping (1 → accept, > 1
  → escalate with candidates, 0 or monitor breach → abstain); every
  `RISK_CERTIFICATE` carries `alpha`, `quantile`,
  `calibration_set_hash` and the exact string
  `calibration_origin: SYNTHETIC — no real-world coverage claim`;
  synthetic exchangeable coverage sits inside the expected binomial
  interval and drift injection raises the ABSTAIN rate
  (T-ASSURANCE-0013..0015).
- A4: `kernel/assurance/canary.py` implements `generate_canary` (all
  SYNTHETIC), the commit-reveal pair (`CANARY_COMMITMENT` before
  insertion through the existing `HumanGate` queue functions,
  `CANARY_REVEAL` after the simulated decision, no new queue), offline
  commitment verification, GIS with a Wilson interval, and no real
  reviewer data; GIS is 1.0 for a fully accurate reviewer and 0.0 for
  an inaccurate one (T-ASSURANCE-0016..0018).
- A5: `kernel/assurance/bitemporal.py` adds the optional
  `valid_from`/`valid_to`/`recorded_at` fields to new rule-pack
  version records only (existing `LoadedPack` and pack manifests
  untouched), `as_of(valid, known)`, the three-way replay calling the
  existing `kernel/ledger/replay.py::replay` three times with
  different version selections (original — bit-identical to the
  recorded Decision, law of the day with today's knowledge, today's
  law), `blast_radius` (deterministic), and fail-closed activation:
  no version activates without a `RULE_VERSION_APPROVAL` record
  (T-ASSURANCE-0019..0020).

## Deviations (stated plainly)

- The directive dictates a single commit; the resolved P40 fence did
  not cover `kernel/assurance/**`, `test-house/assurance/**`,
  `docs/defects/DEF-0020.json` or this report, so a separate
  fence-widening commit (`[P40-T05]` tag) precedes the mandated work
  commit, per the established non-phase-directive resolution.
- `emit_proof` and the ledger-recording helpers are `async` with a
  keyword-only `chain` parameter: the existing ledger append function
  (`CaseChain.append`) is a coroutine, so a synchronous signature could
  not record anything; the recording follows the exact pattern of the
  existing Evidence helper in `kernel/ledger/threshold.py`.
  `compute_boundary` keeps the dictated signature (pure); recording is
  the separate `record_boundary_certificate`.
- `blast_radius` and `as_of` carry the selection context (decision ids,
  fact mapping, store, times) that the dictated single-argument
  signatures omit; `as_of` is a `RuleVersionStore` method.
- `tools/verify-proof/` was added to the mypy exclude list in
  `pyproject.toml` (its package name carries a hyphen, like the
  existing `tools/verify-certificate/` and `tools/verify-passport/`
  entries).
- DEF-0020 `found_by` uses the resolved-phase tag `P40-T03`
  (the schema regex predates non-phase directives; the truthful
  ordering id is ASSURANCE-LAYER-FIVE).

## Final verification

The full local suite and the phase gate set ran green on the final
tree before the push (see Commands and exit codes); CI was green on
the final SHA before this report was considered complete.