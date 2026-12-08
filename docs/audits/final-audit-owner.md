# Final Audit — Owner Checklist (P36-T02)

Auditor: the owner, by hand. This is the second of the three final audits
(P36-T01 agent audit and P36-T03 evaluation audit are recorded separately).
Every item below is verified by hand against the repository; no item is
automated here. Each item names the record to open and what to confirm.

## Merge and branch

1. Merge the P36 pull request (branch `phase/36-final-triple-audit`) and
   confirm the Actions run on `main` is green after the merge.
2. Confirm `docs/state/STATE.json` shows `last_completed_phase: P36` after
   the post-merge state sync commit, and that `previous_merge_hash` is the
   P36 merge commit.
3. Confirm the local and remote `phase/36-final-triple-audit` branches are
   deleted after the merge.

## Presentation surface

4. Open `README.md` and confirm the Build Progress table shows
   `| P36 | Final Triple Audit and Release Lock | ✓ December 2026 |` and
   that every phase row P01–P36 is ticked.
5. Confirm the hero line of `README.md` shows the build badge for the
   P36 phase-end gates and the level label line describes the engineering
   target, not a present claim.
6. Confirm the line `PROJECT COMPLETE. Ready for owner presentation.` was
   printed at P36-END2 and is quoted in `docs/phase-reports/P36.md`.

## Audit records

7. Open `docs/audits/final-audit-agent.md` (P36-T01) and confirm it lists
   every gate of `tools/gate/catalogue.toml` with its command and exit
   code, each 0.
8. Open `docs/audits/final-audit-owner.md` (this document) and confirm each
   item below was checked.
9. Open `docs/audits/final-audit-eval.md` (P36-T03) and confirm it re-ran
   every gate with each exit code 0.
10. Open `docs/phase-reports/P36.md` and review the P36-RISK section;
    record acceptance of each residual risk named there.

## Release record

11. Open `docs/release/RELEASE-1.0.0.md` and confirm the production tree
    hash matches the stamp in `docs/audits/security-audit-register.json`
    and `claims/register.json`, and that the record states no provenance
    and no signing are available in a local build.
12. Open `docs/release/owner-decisions.md` and walk every entry: each open
    decision (D-…), each UNVERIFIED verification item (V-…), each risk at
    or above the register threshold, and the tag and deployment
    authorizations. Record the owner decision for each.
13. If the release tag is authorized: create the annotated tag `v1.0.0` on
    the P36 merge commit, without any signature or attribution line, and
    confirm the release workflow attaches the image archive, the SBOM, the
    release manifest and SHA256SUMS to the draft release; verify the
    downloaded artifacts against SHA256SUMS.

## Safety defaults

14. Confirm no deployment happened: the candidate ran only in the local
    drill bundle, and no environment received it.
15. Confirm every test of the project ran on SYNTHETIC data and no real
    cargo, tenant or case data was processed.
16. Confirm the registers under `risk-management/registers/` show the
    acceptance status the owner intends; an unaccepted risk above the
    threshold stays listed in `docs/release/RELEASE-1.0.0.md`.
