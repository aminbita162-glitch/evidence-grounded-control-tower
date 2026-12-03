# Design Invariants

Each invariant is testable and has an automated check in the architecture
conformance test suite (Part 3 §3.22).

| ID | Invariant | Automated check |
|---|---|---|
| I1 | No decision without evidence: every Decision references the Facts, Rule versions and sources that produced it. Missing evidence yields ABSTAIN. | ARC-03, `arch` gate |
| I2 | Determinism: identical Facts, rule versions, configuration and evaluation time always yield identical RuleResults and Decisions, bit for bit. | ARC-07, `replay` gate |
| I3 | Documents are data: content of any input document never becomes an instruction, a tool call or a policy. | SEC-22, `containment` gate |
| I4 | The model proposes, never decides: a model may extract, propose and explain. A proposal takes effect only after deterministic verification and, for irreversible effects, human approval. | ARC-03, `containment` gate |
| I5 | Fail closed: any error, invalid pack, missing source or budget breach yields ABSTAIN or ESCALATE, never ALLOW. | `arch` gate, `chaos` gate |
| I6 | No external effect without a human gate and a recorded approval. | ARC-14, `e2e` gate |
| I7 | Evidence is append-only and tamper-evident; any record can be verified offline. | ARC-06, `replay` gate, `chain` gate |
| I8 | Every datum carries a label and a source_id; output labels never exceed the weakest input label. | ARC-05, `labels` gate |
| I9 | Per-case cost never exceeds the case budget; the model is not called when a deterministic path suffices. | ARC-11, `perf` gate |
| I10 | Capabilities are packs: adding or changing a capability never changes the Kernel. | ARC-01, `arch` gate |
| I11 | A human never rewrites a Decision; approvals and overrides are separate records that reference it. | ARC-06, `integration` gate |
| I12 | Memory is governed: nothing is remembered except through a Kernel write path with provenance, label, scope, retention and expiry. | `arch` gate |
| I13 | Tenants are isolated: no read or write crosses a tenant boundary, at the database, cache, storage, log and key levels. | ARC-08, `leakage` gate |
| I14 | Agents are contained: an agent cannot choose its goal, its next step, its tools, its destinations or its autonomy level; all are fixed by signed configuration and enforced outside the agent. | ARC-10, `containment` gate |

Each invariant named here exists as a named check in the architecture tests.
See [`../reference/gates.md`](../reference/gates.md) for the gate catalogue.
