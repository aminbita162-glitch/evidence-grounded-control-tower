# RB-02 Deployment and rollback

Status: complete. Template: trigger, owner action, steps, verification, ledger record.
All data in the rehearsal is SYNTHETIC.

## Trigger

A new image digest is ready for release, or a released image exceeds its error budget or fails its canary.

## Owner action

The operator names the previous and the candidate digest and the measured error rate; only digests that are pinned by SHA-256 are accepted.

## Steps

1. Release the candidate with the canary release tool (`tools/ops/canary_release.py`); it probes the candidate with the canary case before the active pointer moves.
2. A failing canary or an error rate above the `api_errors` budget rolls the pointer back to the previous digest.
3. A release that names a previous digest other than the active one is refused, so two concurrent releases cannot overwrite each other.

## Verification

The deployment chain shows the decision (PROMOTED or ROLLED_BACK) with its reason, and the chain verifies with the standalone verifier.

Rehearsal on the demo stack (the docs gate runs this command and compares the output):

```text
$ python -m tools.docs.stack rb-02-deploy-rollback
release with a healthy candidate: PROMOTED (CANARY_PASSED)
release with a failing candidate: ROLLED_BACK (CANARY_FAILED)
release over the error budget: ROLLED_BACK (ERROR_BUDGET)
release against a stale digest: refused (RELEASE_PREVIOUS_DIGEST_MISMATCH)
```

## Ledger record

Each release decision is one record on the deployment chain (`tools/ops/rollback.py`).
