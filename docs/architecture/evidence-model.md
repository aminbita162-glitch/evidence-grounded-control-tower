# Evidence Model

The Evidence Ledger is an append-only, hash-chained record (Part 3 §3.5).

## Record structure

Each record contains:
`seq`, `id`, `tenant_id`, `case_id`, `stage`, `actor`, `type`,
`payload_hash`, `salt_id`, `payload_ref`, `prev_hash`, `record_hash`,
`alg`, `schema_version`.

`seq` is gap-free per chain and assigned under a per-case lock.
`actor` is the pair `{kind, id}` where kind is ROLE, HUMAN or SYSTEM.
Display names are never stored; role identifiers are the only form in
the ledger.

## Hash domain tags

Every hash uses a domain-separation prefix:

| Purpose | Tag |
|---|---|
| Payload | `ctc/payload/v1` |
| Record | `ctc/record/v1` |
| Merkle leaf | `ctc/leaf/v1` |
| Merkle node | `ctc/node/v1` |
| Checkpoint | `ctc/commit/v1` |
| Build chain | `ctc/build/v1` |

Cross-purpose replay fails because tags are unique per purpose.

## Merkle tree and checkpoints

Binary Merkle tree built in the style of RFC 9162. A signed checkpoint
is written every 100 records and at case close. Each checkpoint is
co-signed by a witness component with its own Ed25519 key.

Verification levels:
- **SELF-ATTESTED** — no valid witness co-signature.
- **WITNESSED-LOCAL** — witness run by the operator.
- **WITNESSED-EXTERNAL** — witness run by another party.
- **ANCHORED** — witnessed, with a verified anchor receipt.

## Verify and replay

`verify --structural` recomputes hashes, chains, trees, checkpoints and
signatures without any payload; works after crypto-erasure.

`verify --full` also recomputes payload hashes; a record whose payload
was erased is reported ERASED (not a failure).

`replay` given a case export and pinned pack versions re-runs Rules and
Decision with the recorded evaluation time and recorded model outputs.
It must reproduce every RuleResult and Decision exactly.
A mismatch is a defect.

## Cryptographic commitments

Before Rules run, the Kernel records:
`H("ctc/commit/v1" || facts-set hash || pack-set hash || evaluation_time || configuration hash)`.
Replay must reproduce this value.
