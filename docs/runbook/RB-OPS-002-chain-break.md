# Runbook: Evidence Ledger Chain Break

**ID:** RB-OPS-002
**Trigger:** `verify --structural` returns non-zero or a chain break alert fires.

## Trigger

The evidence ledger structural verification fails. This means at least one record
hash does not match the declared hash, the chain link is broken, a Merkle tree
does not verify, or a checkpoint signature is invalid.

## Owner action

1. Stop all writes to the affected chain immediately.
2. Determine the scope: which tenant, which case, which record range.

## Steps

1. Run `python -m kernel.ledger.verify --structural --tenant <id>` and capture the full output.
2. Identify the first failing record by sequence number.
3. Compare the failed record against the last known-good checkpoint.
4. Determine whether the break is caused by: a code defect, infrastructure failure,
   or a tampering event.
5. For a code defect: apply the fix, regenerate affected hashes (do not alter original
   payloads), re-verify.
6. For infrastructure failure: restore from backup, re-verify, record the restoration.
7. For a suspected tampering event: treat as a P1 security incident; preserve all
   original data, notify the owner, and do not attempt self-repair.
8. After repair, run `verify --structural` to completion and confirm exit 0.
9. Regenerate all affected checkpoints with the witness component.

## Verification

`python -m kernel.ledger.verify --structural` exits 0 for all tenants.

## Ledger record

A `type=CHAIN_REPAIR` record (or `type=CHAIN_BREAK_INVESTIGATED`) written after
the incident.
