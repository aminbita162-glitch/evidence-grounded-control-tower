# Data Model and Privacy

Evidence-Grounded Control Tower — data model, classes, and privacy considerations.
Source: Part 3 §3.5, Part 7.

## Data classes

| Class | Contents | Retention | Erasure mechanism |
|---|---|---|---|
| Claim data | Document bytes stored by SHA-256 hash | Until case close + retention period | Crypto-erasure (data key destruction) |
| Fact records | Typed assertions with provenance, label, source_id | Linked to case | Crypto-erasure with the case |
| Evidence ledger | Append-only hash-chained records (hashes only after erasure) | Structural data: indefinite; payloads: case retention period | Payload crypto-erasure; structural chain is preserved |
| Session data | Active user sessions and tokens | TTL set at creation; max 24 hours | TTL expiry + explicit revocation |
| Precedent memory (M3) | Statistical aggregates below k-threshold | Configurable rolling window | Tenant-scoped deletion; k-anonymity enforced |
| Governance data | Audit logs and reports | Minimum 7 years (configurable) | Cannot be erased; privacy controls limit what is logged |

## Personal data minimisation

The system is designed to avoid holding personal data where possible:
- Parties are identified by role and reference code, not by personal details.
- Display names are never stored in the evidence ledger.
- Personal identifiers may appear in documents (class: Claim data); they are stored
  only inside the envelope, never in structural records.
- No end-user personal data is used for model training.

## Data sovereignty and region policy

- Each tenant declares an allowed-region set for model calls (Part 3 §3.26).
- A region-policy violation yields REGION_POLICY (HTTP 403) — no model call is made.
- Document bytes and evidence ledger data are stored in the tenant's declared region.

## Erasure

Erasure uses crypto-erasure: the data encryption key (DEK) for each case is
destroyed, making the payload bytes irrecoverable. The structural chain remains
intact and verifiable. See runbook [RB-OPS-003](../runbook/RB-OPS-003-erasure.md).

## Retention defaults

| Data class | Default retention | Configurable |
|---|---|---|
| Documents | 90 days after case close | Yes, by owner |
| Decisions | 7 years | No (regulatory minimum) |
| Evidence chain | Indefinite (structural only after erasure) | No |
| Session tokens | 24 hours | Yes, by owner |

## Privacy notes

The system provides advisory outputs only. A person decides before any irreversible action.
No personal data is included in model prompts unless it appears in uploaded documents
(which are tenant-controlled). Model responses do not contain personal data not already
in the uploaded documents.
