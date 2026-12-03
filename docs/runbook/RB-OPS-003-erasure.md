# Runbook: Tenant Data Erasure Request

**ID:** RB-OPS-003
**Trigger:** A tenant submits a verified data erasure request (right-to-erasure or account closure).

## Trigger

A verified erasure request is received. This may be a legal right-to-erasure
request under applicable data protection law, a customer contract termination,
or an owner-initiated erasure.

## Owner action

1. Verify the identity of the requesting principal against the tenant record.
2. Record the request with a timestamp and the verifying identity.
3. Determine scope: full tenant erasure or specific cases or specific subjects.

## Steps

1. Suspend the tenant (block new writes).
2. For each in-scope case: erase the payload (crypto-erasure — destroy the data key
   for the envelope). The ledger chain remains intact; erased payloads are reported
   ERASED by `verify --full` (not a failure).
3. Remove identifiable data from the application database rows in scope.
4. Remove matching entries from the precedent memory (M3) under the tenant scope.
5. Remove backups in scope under the backup retention schedule (or confirm they will
   be overwritten within the retention window).
6. If full tenant erasure: drop the tenant from the tenant table; revoke all tokens;
   destroy the tenant data key.
7. Run `python -m kernel.ledger.verify --structural --tenant <id>` to confirm
   the chain is intact (erased payloads do not break structural verification).
8. Send a written confirmation to the requesting principal with the erasure timestamp,
   scope, and the method (crypto-erasure).

## Verification

- `verify --structural` exits 0.
- A `verify --full` shows ERASED for the erased records and no FAIL.
- The requesting principal receives written confirmation.

## Ledger record

A `type=DATA_ERASURE` record per erased case (before the data key is destroyed).
