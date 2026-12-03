# Runbook: Backup and Recovery

**ID:** RB-OPS-008
**Trigger:** A backup must be tested or a recovery must be performed after data loss.

## Trigger

Scheduled backup test, infrastructure failure that causes data loss, or owner-initiated
recovery following a confirmed incident.

## Owner action

1. For a scheduled test: initiate from the backup management console.
2. For a recovery: declare a data-loss incident and assign an incident commander.

## Steps

### Backup (automated, runs on the schedule defined in `deploy/backup.yaml`):
1. The host platform snapshots the database every 24 hours.
2. Snapshots are retained for 30 days (configurable in `deploy/backup.yaml`).
3. Encrypted backup archives are written to the configured remote store.
4. The backup job writes a `type=BACKUP_COMPLETED` record on the system chain.

### Recovery test (run monthly or after any infrastructure change):
1. Provision a clean isolated environment.
2. Restore the most recent snapshot.
3. Run `python -m kernel.ledger.verify --structural` on the restored database.
4. Run the smoke test suite: `pytest test-house/ -m e2e`.
5. Record the test result in a recovery test ledger record.
6. Destroy the isolated environment.

### Recovery after data loss:
1. Identify the last clean snapshot from the backup store.
2. Restore the snapshot to the production database.
3. Replay any evidence ledger records received after the snapshot timestamp
   from the outbox or message queue archive.
4. Run `verify --structural` to confirm the restored chain is intact.
5. Resume normal operation; alert tenants of the recovery window.

## Verification

- `verify --structural` exits 0 on the restored system.
- Smoke tests pass.
- Tenants can access their cases and their data integrity is confirmed.

## Ledger record

`type=RECOVERY_COMPLETED` on the system chain with the snapshot timestamp and
the recovery-window end timestamp.
