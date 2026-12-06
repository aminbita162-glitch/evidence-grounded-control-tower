# P31 STOP 2

## Phase and task

P31 Documentation. Recovery position P31-T03 on `phase/31-documentation` at `4e710f5`.

## Condition

Part 1 §§5.2, 7.1, 7.5a and 8.4, and PHASE-31 §3. The locked environment is missing the required browser test tool. The interruption check rejects the preserved paths at the T03 recovery position.

## What happened

The owner-authorized phase registration added P31 as a class M phase depending on P30. The protected baseline was regenerated with the gate. The matching README Build Progress row is open. The ordinary recovery check accepts the working tree with its existing STOP report. The interruption check rejects it under the T03 path rule. The existing generator change, test index and STOP report remain in place.

## Attempts and evidence

- `gate phase exit P31` now recognizes P31 and exits 1 on the dirty tree. `gate phase entry P31` exits 1 on the dirty tree. `gate phase recovery P31` exits 0 and `gate phase recovery P31 --interruption` exits 1.
- `gate directive --cross-check`, `gate run docs`, `gate run generated-files`, `gate run protect`, `gate run scope` and `git diff --check` each exit 0. The hygiene module exits 0 with `NOT_RUN_LOCAL`.
- `gate run claims` exits 1 on the current tree. The claims module identifies wording in `docs/reference/glossary.md:35` and `docs/security/data-model.md:49`. The same module exits 0 in a snapshot of the P30 merge. The frozen production paths match the P30 merge.
- The directive lists Playwright for P27. `pyproject.toml` and `uv.lock` omit it, and the project interpreter cannot import it. A lockfile-only installation therefore cannot provision the browser steps for T04 and T08. The Docker status command also exits 1 because the Docker socket is inaccessible in this session. No retries were made.

## Owner decision and options

Provide a baseline with the locked browser tool and access to the demo stack, or authorize the dependency and lockfile changes and the corresponding P31 scope exception. Confirm a recovery procedure that keeps the existing files while permitting T03 to proceed, and authorize correction of the T01 glossary wording if the current baseline is retained.

## Preserved state

The branch remains at `4e710f5`, the T01 and T02 ledger lines are intact, and `STATE.json` and the directive are unchanged. The registry, protected baseline and README changes are local. No commit, push or pull request was made.

## Resolution

The owner's command to execute P31 completely resolved this STOP. The
pinned browser test tool was added to the dev set and the lock file
(960a6e51), and the tree-hash stamp was renewed after the lock update
(52c49de5). The claims wording in the glossary and the data model was
corrected (84db76fc). The data model document was later replaced by the
generated `docs/data-and-license.md` (d54d0bd8). `gate run claims` exits 0.
The demo stack used by T03, T04 and T08 is the in-process stack, so no
Docker socket was needed. Frozen production paths are unchanged against
`main`.
