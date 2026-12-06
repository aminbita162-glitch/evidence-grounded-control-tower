# RB-01 Start and stop

Status: complete. Template: trigger, owner action, steps, verification, ledger record.
All data in the rehearsal is SYNTHETIC.

## Trigger

A planned start of the stack after installation, maintenance or a host restart, or a planned stop before maintenance.

## Owner action

The operator on duty announces the window to the reviewers and confirms that no Human Gate approval is in progress.

## Steps

1. Start the bundle described in `deploy/bundle/README.md` with the production configuration; the start guard refuses demo mode and the test principal in that configuration.
2. Wait until the health and readiness operations both answer with status 200.
3. Run the canary case of RB-08 before the stack takes work.
4. To stop, refuse new commands with a tenant freeze (RB-07) when cases are in flight, then stop the bundle.

## Verification

Health and readiness answer 200 after the start; no request is answered after the stop.

Rehearsal on the demo stack (the docs gate runs this command and compares the output):

```text
$ python -m tools.docs.stack rb-01-start-stop
stack: started
GET /api/v1/health: 200
GET /api/v1/ready: 200
stack: stopped
```

## Ledger record

A start or stop creates no case record; the release decision that selects the running image is recorded on the deployment chain (RB-02).
