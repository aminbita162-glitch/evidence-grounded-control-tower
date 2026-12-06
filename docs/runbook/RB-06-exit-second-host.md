# RB-06 Exit to a second host

Status: complete. Template: trigger, owner action, steps, verification, ledger record.
All data in the rehearsal is SYNTHETIC.

## Trigger

The owner decides to move the service to a second host, or the scheduled exit drill.

## Owner action

The owner names the second host; the operator exports the case bundles and the backups.

## Steps

1. Export the case bundles; each bundle carries its records, manifest and root hash.
2. Start the bundle on the second host with the exit drill tool (`tools/ops/exit_drill.py`) and load the export.
3. Verify each bundle on the second host before it takes work.

## Verification

The second host verifies every exported bundle, and an altered bundle fails verification.

Rehearsal on the demo stack (the docs gate runs this command and compares the output):

```text
$ python -m tools.docs.stack rb-06-exit
export bundle records: 5
second host verifies the bundle: yes
altered bundle verifies: no
```

## Ledger record

Each bundle manifest carries the record count, the root hash and the bundle hash; the second host checks them on import.
