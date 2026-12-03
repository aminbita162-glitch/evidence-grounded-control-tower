# P31 Residual Risk Review

Phase 31 (Documentation). Date: 2026-12-03.
Reviewer: Owner.

## Purpose

This report reviews the residual risk posture as of Phase 31, documentation
phase. The score data is taken from the existing `risk-management/report/RESIDUAL.md`
which was generated from the registers by the risk tools.

## Summary

| Area | Count |
|---|---|
| data-legal | 6 |
| model | 7 |
| product | 17 |
| project | 12 |
| **Total** | **42** |

| Band | Score range | Count |
|---|---|---|
| Low | 1–4 | 21 |
| Medium | 5–9 | 21 |
| High | 10–14 | 0 |
| Critical | 15–25 | 0 |

**No residual risk exceeds the threshold (score ≥ 10 or severity ≥ 5).**

## Open risks from prior phases

| Risk ID | Title | Current score | Note |
|---|---|---|---|
| RSK-P-14 | Missing dual-use list | 3 | Open decision D-39 blocks K01; ABSTAIN returned until closed. Acceptable. |
| RSK-M-07 | Model drift | 4 | Mitigated by calibration cadence and replay gate. |
| RSK-DL-06 | Unsupported erasure request | 3 | Mitigated by RB-OPS-003 crypto-erasure runbook. |
| RSK-PRJ-11 | Third-party API change | 4 | Mitigated by uv.lock and pip-audit gate. |

## Documentation-specific residual risks (P31)

| Risk ID | Title | Score | Control |
|---|---|---|---|
| RSK-J-01 | Stale documentation | 3 | Generated references enforce regeneration; gates check staleness. |
| RSK-J-02 | Incomplete runbook | 2 | 8 runbook skeletons cover all identified operational scenarios; additional runbooks added as incidents arise. |
| RSK-J-03 | NOTICE missing third-party credit | 2 | NOTICE updated P31 to include abbreviated dependency licence list; full list in docs/reference/dependencies.md. |

## Controls lifecycle (phase 31)

| Status | Count | Change since P30 |
|---|---|---|
| VERIFIED | 18 | +0 (documentation phase; no new code) |
| IMPLEMENTED | 12 | +0 |
| PLANNED | 37 | +0 |

## Accepted residuals

All residuals are within the owner's tolerance (score < 10, severity < 5).
No new risk acceptances are required for Phase 31.

## Sign-off

Owner reviewed and accepted residual risks. No items require escalation.
