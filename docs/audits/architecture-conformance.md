# Architecture Conformance Report

Every item of Part 3 §3.22 and invariants I1–I14 of §3.1 is mapped to the checks or gates that verify it, with their latest results.

**Production tree hash:** `d22006ce3270e5751176995e57efa5d95775d877ac999ce50a7b6d67e9a53024`

Every item has at least one passing check. Every check has a seeded negative control (a deliberately violating fixture that the check must reject).

## Invariants (§3.1)

| ID | Description | Checks | Pass | Neg.Ctrl |
|---|---|---|---|---|
| I1 | No decision without evidence: every Decision references the … | unit, property, replay, T-ARC-0001 | ✓ | ✓ |
| I10 | Capabilities are packs: adding or changing a capability neve… | arch, contract, T-ARC-0010 | ✓ | ✓ |
| I11 | A human never rewrites a Decision; approvals and overrides a… | replay, unit, T-ARC-0011 | ✓ | ✓ |
| I12 | Memory is governed: nothing is remembered except through a K… | unit, leakage, T-ARC-0012 | ✓ | ✓ |
| I13 | Tenants are isolated: no read or write crosses a tenant boun… | leakage, integration, T-ARC-0013 | ✓ | ✓ |
| I14 | Agents are contained: an agent cannot choose its goal, its n… | containment, T-ARC-0014 | ✓ | ✓ |
| I2 | Determinism: identical Facts, rule versions, configuration a… | replay, differential, T-ARC-0002 | ✓ | ✓ |
| I3 | Documents are data: content of any input document never beco… | containment, T-ARC-0003 | ✓ | ✓ |
| I4 | The model proposes, never decides: a model may extract, prop… | eval, e2e, T-ARC-0004 | ✓ | ✓ |
| I5 | Fail closed: any error, invalid pack, missing source or budg… | unit, property, chaos, T-ARC-0005 | ✓ | ✓ |
| I6 | No external effect without a human gate and a recorded appro… | e2e, containment, T-ARC-0006 | ✓ | ✓ |
| I7 | Evidence is append-only and tamper-evident; any record can b… | replay, T-ARC-0007 | ✓ | ✓ |
| I8 | Every datum carries a label and a source_id; output labels n… | labels, data, T-ARC-0008 | ✓ | ✓ |
| I9 | Per-case cost never exceeds the case budget; the model is no… | perf, unit, T-ARC-0009 | ✓ | ✓ |

## Architecture Conformance Items (§3.22 / §7.4)

| ID | Section | Description | Checks | Pass | Neg.Ctrl |
|---|---|---|---|---|---|
| 3.22-01 | §3.22 | Import boundaries hold (§3.18): views import only the A… | arch, T-ARC-0015 | ✓ | ✓ |
| 3.22-02 | §3.22 | No floating-point money anywhere in the production code… | arch, lint, T-ARC-0016 | ✓ | ✓ |
| 3.22-03 | §3.22 | No wall-clock access inside rules (determinism guard).… | arch, lint, T-ARC-0017 | ✓ | ✓ |
| 3.22-04 | §3.22 | Determinism: run twice, compare hashes — identical inpu… | replay, differential, T-ARC-0018 | ✓ | ✓ |
| 3.22-05 | §3.22 | Replay equality: ledger replay reproduces every Decisio… | replay, T-ARC-0019 | ✓ | ✓ |
| 3.22-06 | §3.22 | Ledger, tree, checkpoint, proof, commitment and signatu… | replay, T-ARC-0020 | ✓ | ✓ |
| 3.22-07 | §3.22 | Known-answer vectors for the hash and signing functions… | unit, T-ARC-0021 | ✓ | ✓ |
| 3.22-08 | §3.22 | Tamper detection: a changed record fails verification.… | replay, unit, T-ARC-0022 | ✓ | ✓ |
| 3.22-09 | §3.22 | Interpreter versus generated evaluator agreement (diffe… | differential, T-ARC-0023 | ✓ | ✓ |
| 3.22-10 | §3.22 | Every rule has citation, window and label.… | data, unit, T-ARC-0024 | ✓ | ✓ |
| 3.22-11 | §3.22 | Every pack has golden tests that pass.… | unit, generated-files, T-ARC-0025 | ✓ | ✓ |
| 3.22-12 | §3.22 | No model call outside the adapter (Model Gateway bounda… | arch, eval, T-ARC-0026 | ✓ | ✓ |
| 3.22-13 | §3.22 | Every external call passes the broker.… | arch, containment, T-ARC-0027 | ✓ | ✓ |
| 3.22-14 | §3.22 | Every API operation appears in the OpenAPI contract.… | contract, T-ARC-0028 | ✓ | ✓ |
| 3.22-15 | §3.22 | No Decision with a SECONDARY-or-weaker datum is ALLOW (… | labels, unit, T-ARC-0029 | ✓ | ✓ |
| 3.22-16 | §3.22 | No rule reads a non-VERIFIED fact.… | unit, property, T-ARC-0030 | ✓ | ✓ |
| 3.22-17 | §3.22/§7.4 | Budgets enforced: per-case and per-phase budgets are ch… | perf, unit, T-ARC-0009 | ✓ | ✓ |
| 3.22-18 | §3.22 | No memory write outside the Kernel write path.… | unit, leakage, T-ARC-0012 | ✓ | ✓ |
| 3.22-19 | §3.22 | Every table has a tenant isolation policy (row-level se… | migration, leakage, T-ARC-0013 | ✓ | ✓ |
| 3.22-20 | §3.22 | Cross-tenant leakage suite passes (§3.24).… | leakage, T-ARC-0013 | ✓ | ✓ |
| 3.22-21 | §3.22 | Containment suite passes (§3.30).… | containment, T-ARC-0014 | ✓ | ✓ |
| 3.22-22 | §3.22 | Every capability matches the standard layout (§3.31).… | arch, generated-files, T-ARC-0015 | ✓ | ✓ |
| 3.22-23 | §3.22 | State files consistent with ledger and history (§3.29).… | state, replay, T-ARC-0019 | ✓ | ✓ |
| 3.22-24 | §7.4 | ARC-05: output label equals the weakest input label; we… | labels, data, T-ARC-0008 | ✓ | ✓ |
| 3.22-25 | §7.4 | ARC-07: no capability reads the clock, randomness or th… | arch, replay, T-ARC-0017 | ✓ | ✓ |
| 3.22-26 | §7.4 | ARC-08: every repository call needs a tenant context; r… | leakage, migration, T-ARC-0013 | ✓ | ✓ |
| 3.22-27 | §7.4 | ARC-09: repeated commands change nothing; a state chang… | unit, integration, T-ARC-0022 | ✓ | ✓ |
| 3.22-28 | §7.4 | ARC-11: budgets per case and per phase are enforced; ev… | perf, containment, T-ARC-0009 | ✓ | ✓ |
| 3.22-29 | §7.4 | ARC-14: every output of every capability carries the ad… | e2e, containment, T-ARC-0006 | ✓ | ✓ |
| 3.22-30 | §7.4 | ARC-16: every datum has a source id, label, retrieval m… | labels, data, T-ARC-0008 | ✓ | ✓ |

## Summary

- Items checked: 44
- Items passing: 44
- Negative controls passing: 44
