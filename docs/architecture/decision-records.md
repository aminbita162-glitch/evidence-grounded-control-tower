# Decision Records Index

Engineering decisions recorded during the build.
Source: `docs/decisions/`.

## Decision register

The authoritative list of all D-nn decision ids is in the directive Part 8 §8.4.
Below is the index of files in `docs/decisions/` with their content descriptions.

| File | Phase | Description |
|---|---|---|
| `P12-D3.md` | P12 | Deployment stack and infrastructure decisions |
| `P12-D4.md` | P12 | Container and image configuration |
| `P12-D5.md` | P12 | Trivy scan baseline (image security) |
| `P12-D6.md` | P12 | Restore procedure decisions |
| `P12-D7.md` | P12 | Key lifecycle decisions |
| `P12-D8.md` | P12 | Operational budget decisions |
| `P12-D9.md` | P12 | Deployment form selection |
| `P12-D12.md` | P12 | Numeric design parameters |
| `P12-D14.md` | P12 | Git timestamp exception |
| `P14-coverage.md` | P14 | Coverage baseline for intake capability |
| `P15-coverage.md` | P15 | Coverage baseline for P15 |
| `P16-coverage.md` | P16 | Coverage baseline for P16 |
| `P16-post-merge-scope.md` | P16 | Post-merge scope reconciliation |
| `P17-entry.md` | P17 | Entry verification record |
| `P19-closure-reconciliation.md` | P19 | Closure reconciliation |
| `P19-closure-repair-D1902.md` | P19 | Repair decision for D19-02 |
| `run-parameters.md` | Multiple | Run parameters (protected file; owner only) |

## Decisions referenced by the README

Transcribed from the decision register of the directive (Part 8 §8.4) for the
decisions that `docs/planned-work.toml` names.

| Decision | Subject | Status |
|---|---|---|
| D-39 | Publisher of the dual-use or strategic-goods control list (source SRC-DUAL-USE) | OPEN |
| D-40 | Optional local scan reader behind the Document Reader interface; OCR-sourced facts stay PROPOSED until a reviewer confirms | APPROVED |
| D-41 | Pack Authoring Kit (commands, label ceiling, no label promotion by tools) | APPROVED |

## Open decisions

Open decisions (status OPEN in the register) block the features that depend on
them. See the full register in `docs/decisions/` and Part 8 §8.4 of the directive.

Key open decision: D-39 — publisher of the dual-use or strategic-goods control
list (SRC-DUAL-USE). Until closed, cases requiring goods-control screening end
in ABSTAIN with reason `K01.ABSTAIN.LIST_UNAVAILABLE`.
