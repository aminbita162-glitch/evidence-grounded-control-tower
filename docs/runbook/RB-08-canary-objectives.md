# RB-08 Canary and objectives

Status: complete. Template: trigger, owner action, steps, verification, ledger record.
All data in the rehearsal is SYNTHETIC.

## Trigger

The canary schedule (every 300 seconds), a start (RB-01), a release (RB-02) or a restore (RB-05).

## Owner action

The operator reads the canary result and the objective evaluation; a missed objective opens the incident checklist (RB-09).

## Steps

1. Run the SYNTHETIC canary case through the whole pipeline with the canary tool (`tools/canary/__init__.py`).
2. Evaluate the service objectives (availability, latency at the 99th percentile, canary pass rate) declared as data in the same module.
3. Compare trace records with ledger records; any gap raises an alert.

## Verification

The canary passes, carries the SYNTHETIC label and every objective is met.

Rehearsal on the demo stack (the docs gate runs this command and compares the output):

```text
$ python -m tools.docs.stack rb-08-canary
canary passed: yes
canary decision: ABSTAIN
canary label: SYNTHETIC
canary interval in seconds: 300
objective availability: met
objective latency_p99: met
objective canary_pass_rate: met
```

## Ledger record

The canary case produces its own SYNTHETIC case records and Passport; they never mix with tenant cases.
