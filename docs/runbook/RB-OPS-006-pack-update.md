# Runbook: Rule Pack Update

**ID:** RB-OPS-006
**Trigger:** A new or revised rule pack must be deployed to production.

## Trigger

A new version of a rule pack is ready. This may be driven by a regulatory change
(signalled by K10) or by a correction to existing rules.

## Owner action

1. Confirm that the new pack version has passed the full pack validation gate.
2. Create a deployment task with the pack version, the activation date, and the
   justification.

## Steps

1. Upload the new pack via the pack management endpoint:
   `PUT /api/v1/packs/{pack_id}/versions/{version}`.
2. Set the activation date and the validity window (not_before, not_after).
3. Run the full regression test suite with the new pack against the SYNTHETIC
   scenario set: `pytest test-house/ -m slow --pack-version {version}`.
4. Confirm all regression tests pass.
5. Activate the pack: `POST /api/v1/packs/{pack_id}/activate`.
6. Run one live smoke case with a known expected result.
7. Monitor for 15 minutes; check that no unexpected ABSTAIN or ESCALATE outcomes
   are produced on previously resolved cases.
8. If a regression is detected: deactivate the new pack version; re-activate the
   previous version; file a defect.

## Verification

- All regression tests pass.
- Smoke case outcome matches the expected result.
- No unexpected ABSTAIN or ESCALATE outcomes in the 15-minute window.

## Ledger record

The pack management endpoint writes `type=PACK_ACTIVATED` automatically.
