# RB-03 Key rotation

Status: complete. Template: trigger, owner action, steps, verification, ledger record.
All data in the rehearsal is SYNTHETIC.

## Trigger

The rotation period of the tenant key has passed, a person with key access leaves, or key compromise is suspected (RB-09).

## Owner action

The administrator starts the rotation for the named tenant; in a suspected compromise the tenant is frozen first (RB-07).

## Steps

1. Rotate the tenant key with the key lifecycle service (`kernel/crypto/keylifecycle.py`); a new key id is issued.
2. The previous key is kept for verification of the records it signed and is no longer used for new records.
3. Record the rotation in the key history.

## Verification

The new key id differs from the old one, the old key still verifies earlier records and the key history shows the rotation event.

Rehearsal on the demo stack (the docs gate runs this command and compares the output):

```text
$ python -m tools.docs.stack rb-03-key-rotation
new key differs from old key: yes
old key kept for verification: yes
rotation period in days: 90
key history events: rotated
```

## Ledger record

The key history records the rotation event with the tenant id; see `docs/key-lifecycle.md`.
