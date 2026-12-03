# Runbook: Incident Response

**ID:** RB-OPS-001
**Trigger:** A production incident is detected (system unavailability, data integrity alert, CI red, or owner notification).

## Trigger

A production incident is detected by monitoring, automated alerting, CI, or the
support channel. Indicators: HTTP 5xx spike, container crash-loop, database
connection failure, evidence ledger chain break, or owner-initiated investigation.

## Owner action

1. Assign an incident commander (the owner, or a delegate with explicit authority).
2. Mark the incident as open with a timestamp and severity (P1 / P2 / P3).
3. Notify affected tenants within the SLA window.

## Steps

1. Identify the failing component from monitoring dashboards and structured logs.
2. Isolate the component if necessary (disable the route or queue; do not delete data).
3. Capture the full context: pod/container logs, database slow-query log, Python traceback.
4. Apply the smallest fix that restores service or rolls back the failing deployment.
5. Run the full gate suite on the restored system before marking the incident closed.
6. Record the root cause and corrective action in the incident ledger entry.
7. Create a follow-up task if the root cause requires a code or configuration change.
8. Close the incident with a written post-incident review (PIR) if severity is P1 or P2.

## Verification

- All CI gates pass on the restored state.
- Evidence ledger chain verifies (`python -m kernel.ledger.verify --structural`).
- No new P1/P2 alerts fire within 30 minutes of restoration.

## Ledger record

One evidence record per incident:
`type=INCIDENT_OPENED`, `type=INCIDENT_RESOLVED`, and (for P1/P2) `type=PIR_COMPLETED`.

## Contacts

See `deploy/CONTACTS.md` (not under version control; owner file).
