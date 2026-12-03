# Documentation Test Suite

T-DOCS-0101 to T-DOCS-0180 test the documentation produced in Phase 31.

## Coverage

| Task | Test range | Description |
|---|---|---|
| P31-T01 | T-DOCS-0101 to T-DOCS-0120 | Generated references: capabilities, error codes, labels, gates, sources, dependencies, test index |
| P31-T02 | T-DOCS-0121 to T-DOCS-0130 | Architecture documents: overview, pipeline diagram, invariants, isolation matrix, evidence model |
| P31-T03 | T-DOCS-0131 to T-DOCS-0145 | Operations runbook skeletons: 8 runbooks, required sections, substantive content |
| P31-T04 | T-DOCS-0146 to T-DOCS-0160 | Usage guide: 5 reader sections, SYNTHETIC examples, API path, capability IDs |
| P31-T05 | T-DOCS-0161 to T-DOCS-0170 | Data, security and licence: NOTICE, security controls, data model, licence summary |
| P31-T06 | T-DOCS-0171 to T-DOCS-0176 | Residual risk report: no high/critical risks, documentation risks, sign-off |
| P31-T08 | T-DOCS-0177 to T-DOCS-0180 | Hero capture: dry-run, capture steps, script existence |

All tests carry the speed marker `@pytest.mark.fast`.

## Running

```
pytest test-house/docs/ test-house/media/ -m fast -q
```
