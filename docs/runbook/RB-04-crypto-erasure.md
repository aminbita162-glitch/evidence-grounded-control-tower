# RB-04 Crypto-erasure

Status: complete. Template: trigger, owner action, steps, verification, ledger record.
All data in the rehearsal is SYNTHETIC.

## Trigger

A tenant leaves, a retention period ends, or an erasure request for a tenant is accepted by the owner.

## Owner action

The administrator confirms the tenant id and that no legal hold is recorded for it, then starts the erasure.

## Steps

1. Erase the tenant keys with the envelope service (`kernel/crypto/envelope.py`); encrypted payloads of that tenant become unreadable.
2. Ledger records keep their hashes, so the chain stays verifiable while the erased content cannot be read.
3. Confirm that the tenant is marked erased.

## Verification

A payload that was readable before the erasure is unreadable after it, and the tenant is marked erased.

Rehearsal on the demo stack (the docs gate runs this command and compares the output):

```text
$ python -m tools.docs.stack rb-04-crypto-erasure
payload readable before erasure: yes
payloads erased: 1
payload after erasure: unreadable
tenant marked erased: yes
```

## Ledger record

The key lifecycle service records the erasure as an erased event in the key history (RB-03); the envelope service marks the tenant erased.
