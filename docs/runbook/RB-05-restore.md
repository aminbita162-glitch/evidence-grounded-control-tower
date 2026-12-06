# RB-05 Restore

Status: complete. Template: trigger, owner action, steps, verification, ledger record.
All data in the rehearsal is SYNTHETIC.

## Trigger

Loss or corruption of the database, or the scheduled restore drill.

## Owner action

The operator selects the latest backup of the affected region; the restore target stays inside the same storage region.

## Steps

1. Restore the regional backup into an isolated database with the restore drill tool (`tools/ops/restore_drill.py`); the `restore` gate rehearses this against PostgreSQL 18 on every phase run.
2. Verify the restored ledger offline with the standalone verifier before the restored database takes work.
3. A restored chain that does not verify is not used; the operator restores the previous backup instead.

## Verification

The restored chain verifies offline, and an altered backup is rejected with the number of the first broken record.

Rehearsal on the demo stack (the docs gate runs this command and compares the output):

```text
$ python -m tools.docs.stack rb-05-restore
records in the backup: 5
restored chain verifies offline: yes
altered backup verifies: no (first broken record 3)
```

## Ledger record

The backup manifest carries the archive hash that the restore drill checks before the restore; the restored ledger itself is the record that is verified.
