# Error-Code Registry

Generated from `schemas/errors.json`. Never edit this file.

Error documents follow RFC 9457 problem details with stable codes.

| Code | Title | HTTP status | Description |
|---|---|---|---|
| `MISSING_FACT` | Missing Fact | 422 | A required fact was not present. |
| `UNVERIFIED_FACT` | Unverified Fact | 422 | A fact was not in VERIFIED status. |
| `WEAK_LABEL` | Weak Label | 422 | A datum label is too weak for ALLOW. |
| `RULE_FAILURE` | Rule Failure | 422 | A rule evaluation failed. |
| `VERSION_CONFLICT` | Version Conflict | 409 | A stale version was used. |
| `IDEMPOTENCY_CONFLICT` | Idempotency Conflict | 409 | A duplicate idempotency key was used. |
| `UNKNOWN_TAG` | Unknown Hash Tag | 400 | An unregistered hash tag was used. |
| `INVALID_CONFIG` | Invalid Configuration | 422 | Configuration validation failed. |
| `REGION_POLICY` | Region Policy Violation | 403 | A model call region is outside the tenant profile. |
| `BUDGET_EXCEEDED` | Budget Exceeded | 422 | The per-case budget was exceeded. |
| `QUARANTINED` | Case Quarantined | 423 | The case is under quarantine. |

Count: 11. Source: `schemas/errors.json`.
