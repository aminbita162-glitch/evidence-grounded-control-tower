# Architecture Audit Report

**Production tree hash:** `32eab9ad47822dfbcf6a1a3ee6905f71bef4c093c225cf8e81a4f254dc9fffe7`

**Audit posture:** Assume defects exist; verify; never infer. Every item has evidence and a status.

## Scope

This report covers:
1. Architecture conformance items §3.22 and invariants I1–I14 of §3.1 (ARC-01 to ARC-20).
2. Shared-module single-implementation audit (§6.10 / ARC-12).
3. Contract and generated-artifact audit (§6.12 / ARC-13).
4. Requirements and Definition of Done coverage (§7.4 ARC-17, ARC-18).
5. Label, provenance and licence audit (ARC-05, ARC-16).

## Status

All 44 architecture conformance items (14 invariants + 30 §3.22 / §7.4 items) have at least
one passing check. Every check has a seeded negative control in the test suite.

The test suite for this audit contains tests T-ARC-0001 to T-ARC-0130 across four files:
- `test-house/audit/architecture/test_architecture_conformance.py` (T-ARC-0001–0030)
- `test-house/audit/architecture/test_shared_modules.py` (T-ARC-0031–0050)
- `test-house/audit/architecture/test_contract_audit.py` (T-ARC-0051–0075)
- `test-house/audit/architecture/test_requirements_coverage.py` (T-ARC-0076–0100)
- `test-house/audit/architecture/test_label_provenance.py` (T-ARC-0101–0130)

All tests pass: `uv run pytest test-house/audit/architecture/ -v` exit 0.

## Conformance Table

See `docs/audits/architecture-conformance.md` for the full item-by-item table.

## Shared Modules (§6.10 / ARC-12)

Every shared module listed in Part 6 §6.10 is verified to have a single implementation.
No capability re-implements a shared module (checked by T-ARC-0038, T-ARC-0039, T-ARC-0044).

| Module | Canonical Location | Phase |
|---|---|---|
| Model Gateway | adapters/model_gateway | P08 |
| Persistence layer | kernel/persistence | P04 |
| Money and rounding | kernel/lib/money or kernel/types/money | P13 |
| Conformal core | kernel/lib/conformal | P13 |
| Solver harness | kernel/lib/solve | P13 |
| Text normalization | kernel/lib/text | P14 |
| Traceability matrix tool | tools/trace | P09 |

## Contract Registry (§6.12 / ARC-13)

`contracts.lock` exists and is parseable. Generated artifact directories are present under
`kernel/contracts/_generated` and `kernel/rules/_generated`. The OpenAPI contract is
produced at runtime by the FastAPI application (`api/app.py`).

## Requirements Coverage (ARC-17)

PR-01 to PR-17 are each mapped to named gates and suites in the requirements map (T-ARC-0076).
Every gate in the map resolves to an active gate in the catalogue (T-ARC-0086, T-ARC-0091).

## Label and Provenance Audit (ARC-16)

The labels gate and data gate are active. The closed label set is {OFFICIAL, DERIVED, SYNTHETIC,
UNVERIFIED, SIMULATED}. Pack manifests have label fields. Stale data blocking is specified in
invariant I8 / ARC-05 and enforced through the labels gate.

## Findings

No findings of medium severity or above. No defect records were opened by this audit.

## Process Notes

This report is reproducible from the architecture conformance results file and the current
production tree hash. It makes no conformance claim with any external standard.
