# Usage Guide

Evidence-Grounded Control Tower — practical usage guide.

This guide has five sections, one per reader role:

1. [Customs officer / broker](#1-customs-officer--broker)
2. [Compliance manager](#2-compliance-manager)
3. [Operations and IT](#3-operations-and-it)
4. [Finance and cost controller](#4-finance-and-cost-controller)
5. [Developer and integration engineer](#5-developer-and-integration-engineer)

For reference material (error codes, labels, capabilities) see
[`../reference/`](../reference/).
For architecture details see [`../architecture/overview.md`](../architecture/overview.md).

---

## 1. Customs officer / broker

### What you use

- Consistency graph (F01): checks that documents agree.
- Classification judge (F02): checks the declared HS code.
- Shipment passport (F06): creates the signed record for a case.
- Release and DO orchestrator (K07): sequences the release steps.
- Bilingual intake (K14): processes Arabic and English documents.

### Starting a case

1. Upload documents: `POST /api/v1/cases` with the document files.
   Every document is stored by its SHA-256; duplicates are deduplicated.
2. The system extracts facts from each document using capability K14 (bilingual).
3. After extraction, run the consistency check: `POST /api/v1/cases/{id}/run?capability=F01`.
4. Review the consistency graph output. Any contradiction carries a document locator and
   a reason code.

### Worked SYNTHETIC example: Mixed-language invoice and commercial invoice

```
Case: SC-GUIDE-001 (SYNTHETIC)
Documents supplied:
  - invoice-AR.pdf: Arabic commercial invoice, total AED 48,000
  - invoice-EN.pdf: English commercial invoice, total USD 13,100

Step 1: POST /api/v1/cases  → case_id = CASE-00001
Step 2: Extraction runs (K14 bilingual intake)
  Extracted: amount = 48000, currency = AED, label = OFFICIAL, source = invoice-AR.pdf
  Extracted: amount = 13100, currency = USD, label = OFFICIAL, source = invoice-EN.pdf
Step 3: POST /api/v1/cases/CASE-00001/run?capability=F01
Decision: HOLD
Reason: MISSING_FACT — exchange rate AED/USD not in Source Registry
Evidence: facts record F01-CONTRA-001 cites both invoices

Owner action: add an OFFICIAL AED/USD exchange rate from an admitted source (SRC-FOREX-xx).
```

### Key outputs

- **ALLOW**: goods may proceed; a Passport is generated.
- **HOLD**: a specific fact is missing or contradicted; the reason code explains what.
- **ESCALATE**: a human must review before the case can proceed.
- **ABSTAIN**: evidence is insufficient to decide.

---

## 2. Compliance manager

### What you use

- Dual-use and sanctions screening (K01): checks parties and goods against control lists.
- Pre-audit reconciliation (K03): reconciles declarations with documents.
- Voluntary disclosure navigator (K04): assembles evidence for a correction.
- Governance report generator (K19): produces control-mapping reports.
- Provable compliance certificate (K18): issues the signed certificate.

### Pre-filing check

Before submitting a declaration, run K01 to screen parties and goods:

```
POST /api/v1/cases/{id}/run?capability=K01

Decision: ALLOW
Evidence: SCR-PARTY-001 — principal screened against SRC-OFAC-01 (OFFICIAL)
Evidence: SCR-GOODS-001 — HS 8471.30.9000 not on dual-use list (SRC-DUAL-USE-01)
Certificate: not issued — open decision D-39 blocks dual-use list activation
```

**Current limitation**: D-39 (dual-use list publisher) is OPEN. Until closed,
goods-control screening ends in ABSTAIN. See decision-records.md.

### Audit preparation

Run K03 to reconcile declarations with documents before an audit:

```
POST /api/v1/cases/{id}/run?capability=K03
Report: REP-AUD-001 (attached to case)
Reconciliation: 12 items matched, 1 discrepancy (duty amount)
Reason: RULE_FAILURE — declared value does not match documented CIF value
```

---

## 3. Operations and IT

### What you use

- Governance report (K19): system health reports.
- Resilience report (K20): disruption scenarios.
- Runbooks: [`docs/runbook/`](../runbook/).
- Gates: [`reference/gates.md`](../reference/gates.md).

### Configuration

Per-case budgets are set in the tenant configuration:

```json
{
  "max_model_calls": 20,
  "max_tokens": 60000,
  "max_wall_time_seconds": 120,
  "max_tool_calls": 50,
  "max_workflow_steps": 200
}
```

Exceeding a budget yields ABSTAIN with reason BUDGET_EXCEEDED, never silent truncation.

### Health check

```
GET /api/v1/health
→ { "status": "ok", "chain": "verified", "packs": [ { "id": "...", "status": "ACTIVE" } ] }
```

### Evidence verification

```
python -m kernel.ledger.verify --structural --tenant {tenant_id}
# Exit 0 = clean chain.
```

### Runbook index

| ID | Scenario |
|---|---|
| RB-OPS-001 | Incident response |
| RB-OPS-002 | Chain break |
| RB-OPS-003 | Data erasure request |
| RB-OPS-004 | Model provider outage |
| RB-OPS-005 | Budget breach |
| RB-OPS-006 | Rule pack update |
| RB-OPS-007 | Security vulnerability |
| RB-OPS-008 | Backup and recovery |

---

## 4. Finance and cost controller

### What you use

- Freight invoice audit (L01): audits carrier and forwarder invoices.
- Landed cost estimator (L02): computes full landed cost.
- Duty cash-flow planner (L06): plans duty payments and instalments.
- Charge control (F07): audits demurrage, detention and storage charges.
- Cost-to-serve ledger (L10): attributes costs to cases.

### Worked SYNTHETIC example: Demurrage dispute

```
Case: SC-GUIDE-002 (SYNTHETIC)
Shipment: 2 × 20ft containers, free time = 5 days, carrier = SYNTH-CARRIER-01

Step 1: POST /api/v1/cases  → case_id = CASE-00002
Step 2: Upload: shipping instruction, container charges invoice
Step 3: POST /api/v1/cases/CASE-00002/run?capability=F07

Decision: HOLD
Reason: RULE_FAILURE — invoice claims 7 free days; recorded shipping instruction
         grants 5; excess charge of AED 850 per container not supported by evidence.
Evidence: CHG-001 cites invoice line 3 and shipping instruction clause 4.2
Dossier: dispute-dossier-CASE-00002.pdf (generated)
```

### Landed cost (L02)

```
POST /api/v1/cases/{id}/run?capability=L02
Result: {
  "total_landed_cost": { "amount": 55400, "currency": "AED", "label": "DERIVED" },
  "breakdown": [
    { "component": "CIF", "amount": 48000, "label": "OFFICIAL" },
    { "component": "customs_duty", "amount": 4800, "label": "DERIVED" },
    { "component": "handling", "amount": 2600, "label": "OFFICIAL" }
  ]
}
```

---

## 5. Developer and integration engineer

### What you use

- REST API (`/api/v1`): all case, document, and tenant operations.
- Schemas: `schemas/` for JSON validation.
- Error codes: [`reference/error-codes.md`](../reference/error-codes.md).
- Configuration reference: [`reference/configuration.md`](../reference/configuration.md).
- Gate suite: `python -m tools.gate run <gate-name>`.

### Authentication

Every request requires a bearer token in the `Authorization` header.
Tokens are scoped to exactly one tenant. Create tokens via:
```
POST /api/v1/auth/tokens
{ "tenant_id": "...", "purpose": "api", "ttl_seconds": 3600 }
```

### Creating a case

```http
POST /api/v1/cases
Authorization: Bearer {token}
Content-Type: multipart/form-data

file=@document.pdf
metadata={"reference": "PO-2026-001"}
```

Response:
```json
{ "case_id": "CASE-00003", "status": "INTAKE", "created_at": "..." }
```

### Polling and webhooks

Poll status: `GET /api/v1/cases/{case_id}`
Register a webhook: `POST /api/v1/tenants/{tenant_id}/webhooks`

### Error handling

All errors follow RFC 9457 problem details with stable codes.
Retry on 429 (rate limit) and 503 (unavailable).
Never retry on 409 IDEMPOTENCY_CONFLICT — the original succeeded.
See [`reference/error-codes.md`](../reference/error-codes.md) for the full catalogue.

### SYNTHETIC scenario set

Synthetic scenarios for integration testing are under `data/scenarios/`.
They use `label = SYNTHETIC` and are never valid for a production case.

---

*All examples marked SYNTHETIC above use invented data and never represent real cases.*
