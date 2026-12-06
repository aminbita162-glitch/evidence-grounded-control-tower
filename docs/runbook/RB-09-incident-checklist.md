# RB-09 Incident checklist

Status: complete. Template: trigger, owner action, steps, verification, ledger record.
All data in the rehearsal is SYNTHETIC.

## Trigger

Any alert, a missed objective, a failed verification, or a report from a user or reviewer.

## Owner action

The operator on duty opens an incident record, names its owner and decides on containment within the first step.

## Steps

1. Contain: fire the kill switch for the affected tenant or case (`kernel/containment/killswitch.py`); commands of the target are refused.
2. Suspected cross-tenant exposure: freeze both tenants (RB-07), keep the logs, run the leakage gate and do not lift before the owner decides.
3. Key compromise: freeze the tenant (RB-07), rotate its key (RB-03) and re-verify its chains with the standalone verifier.
4. Model provider outage: the Model Gateway records for every call whether the fallback adapter was used; a fact that was not verified cannot support an ALLOW, so affected cases return HOLD or ABSTAIN.
5. Stale reference data: reference data older than its maximum age cannot support an ALLOW; affected cases return HOLD or ABSTAIN until the pack is refreshed.
6. Recover: lift the kill switch; a tenant freeze is lifted only by the tenant administrator and a deployment freeze only by two platform operators. Then run the canary (RB-08).
7. Review: record the cause, the timeline and the changed controls in the risk register.

## Verification

Commands of the target are refused while the kill switch is active and accepted after the lift; both events are recorded.

Rehearsal on the demo stack (the docs gate runs this command and compares the output):

```text
$ python -m tools.docs.stack rb-09-incident
kill switch fired, commands refused: yes
kill switch lifted, commands accepted: yes
kill switch events recorded: 2
```

## Ledger record

The kill switch keeps an event log with the acting principal for every activation and lift; the incident review is recorded in the risk register.
