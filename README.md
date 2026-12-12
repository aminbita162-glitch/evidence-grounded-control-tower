A person's worth lies in their honesty.
This holds regardless of position, title or role.

![Dubai emblem](docs/assets/dubai-emblem.gif)

## 1 Hero capture

![Animated capture of a synthetic case moving from creation to its Passport in the interactive API documentation.](docs/media/hero.png)

Animated capture of a synthetic case moving from creation to its Passport in the interactive API documentation.

SYNTHETIC DATA

# Evidence-Grounded Control Tower

Evidence-grounded advisory pre-checks for customs and transit cases.

![phase-end gates P40: passed](docs/media/badges/build.svg) ![version: 1](docs/media/badges/version.svg) ![licence: proprietary, all rights reserved](docs/media/badges/licence.svg) ![level label (target): Enterprise Production-Grade Tier 5](docs/media/badges/level.svg)

## 2 Level label

Enterprise Production-Grade Tier 5

Level labels describe an engineering target, not a present claim.

## 4 What it is and is not

| Aspect | Description |
|---|---|
| Is | an advisory pre-check system for customs and transit cases with a verifiable evidence record. |
| Is not | legal advice or customs advice; a filing or declaration system; a replacement for a person's decision. |
| Does | reads case documents; records each fact with its source and label; applies rule packs from listed sources; returns one Decision per capability (ALLOW, ABSTAIN, HOLD, ESCALATE) with reason codes and cited facts; records every Decision in a hash-chained ledger. |
| Does not | file anything with an authority; take an irreversible action without a human gate; use real data in tests. |

The product does not provide legal advice or customs advice.

## 5 Problem and outcome

Customs and transit cases involve many rules, sources and labels, and a wrong advisory output can reach a reviewer or user. Each fact is recorded with its source and label, and each Decision cites the facts it used. The evidence record is hash-chained and can be verified offline.

Project overview: the system reads a case's source documents, records every fact with its provenance and label, applies versioned rule packs from listed sources at an explicit evaluation time, and returns one advisory Decision per capability with reason codes and cited facts. The kernel pipeline runs the eight ordered stages Intake, Extract, Facts, Rules, Decision, Evidence, Human Gate and Passport; every step appends to the hash-chained evidence ledger, a reviewer works the Human Gate before any irreversible action, and the signed case Passport can be verified offline. 40 capabilities cover intake, pre-arrival checks, arrival and clocks, clearance and release, cost control, disruption and change, and assurance and audit.

Outputs are advisory pre-checks based on the listed sources and labels.

## 6 Architecture at a glance

The kernel pipeline has eight ordered stages: Intake, Extract, Facts, Rules, Decision, Evidence, Human Gate and Passport. The pipeline is deterministic from verified facts onward; extraction is replayed from recorded outputs and replay never re-calls a model. One deterministic Manager agent orchestrates five worker agents over typed ports; workers cannot choose their own goal, next step, tools, destinations or autonomy level.

![Pipeline of eight stages and the six roles](docs/architecture/pipeline.svg)

Agents and their roles:

| Agent | Name | Role |
|---|---|---|
| ROLE-MANAGER | Conductor | Executes the DAG of capability invocations; enforces budgets, timeouts, retries and idempotency. No model. |
| ROLE-INTAKE | Reader | Document intake and fact extraction; the only model-backed stage, tool-less and secret-less. |
| ROLE-COMPLIANCE | Verifier | Rule evaluation and Decisions: screening, credentials and transit conditions. |
| ROLE-LOGISTICS | Estimator | Cost, time and exposure computations; solver-backed estimates. |
| ROLE-PLANNER | Planner | Plan candidates verified by a solver; multi-step sequencing. |
| ROLE-RISK | Sentinel | Adversarial review, counter-scenarios and TBML indicators. |

Core workflows:

| Workflow | Path through the system | Output |
|---|---|---|
| Case intake | Documents are ingested, facts extracted with locators, consistency checked across documents | Typed facts with provenance and labels |
| Advisory evaluation | A capability is invoked on the recorded facts of a case | One Decision (ALLOW, ABSTAIN, HOLD, ESCALATE) with reason codes and cited facts |
| Review | Human Gate queue, screening match details, approvals with justification | Recorded approval in the evidence ledger |
| Verification | Offline bundle verifier, decision replay, evidence streaming | Replayable, offline-verifiable case record |

Details: [architecture overview](docs/architecture/overview.md).

## 7 Capabilities

Build state is generated from the phase ledgers and the capability status map: DESIGN ONLY until the phase that completes the capability is merged, BUILT afterwards, and IMPLEMENTED when the capability's implementation is present in merged code.
Data stage: synthetic-data stage; the planned numbers of the usage guide are plans until measured.

| ID | Name | Purpose | Build state |
|---|---|---|---|
| F01 | Intake consistency | Graph of facts across documents; contradictions with citations. | BUILT (P14) |
| F02 | Classification Judge | Judges declared tariff classification; calibrated candidate set or abstain. View: read-only Decision card present; full interactive view remains post-candidate. | BUILT (P15), view-documented |
| F03 | Free-Time Clock & Cost Shield | Remaining free time and accruing charges per container; actions before charges start. View: read-only Decision card present; full interactive view remains post-candidate. | BUILT (P16), view-documented |
| F04 | Regulation Shock Simulator | What-if and as-of evaluation under changed rules or dates. | BUILT (P18) |
| F05 | Disruption Replan | Solver-verified alternative routes, modes and clearance paths. | BUILT (P22) |
| F06 | Shipment Passport | Signed, offline-verifiable record of a case. | IMPLEMENTED (P19) |
| F07 | Charge Control | Audits charges against tariffs and evidence; dispute dossiers. View: read-only Decision card present; full interactive view remains post-candidate. | BUILT (P16), view-documented |
| F08 | Red Customs Officer | Adversarial review: tries to falsify Decisions. | BUILT (P26) |
| K01 | Dual-Use & Sanctions Screening | Parties, goods and routes against registered sanction and dual-use lists. | BUILT (P17) |
| K02 | Credential Sentinel | Licenses, permits, certificates and validity windows. | BUILT (P17) |
| K03 | Pre-Audit Reconciliation | Reconciles declarations, documents and ledger. | IMPLEMENTED (P20) |
| K04 | Voluntary Disclosure Navigator | Assembles evidence for a voluntary correction. | IMPLEMENTED (P20) |
| K05 | Valuation Anomaly | Values inconsistent with documents and reference ranges. View: read-only Decision card present; full interactive view remains post-candidate. | BUILT (P15), view-documented |
| K06 | FZ-Mainland Planner | Movements between FZ and mainland regimes with per-step documents. | BUILT (P21) |
| K07 | Release and DO Orchestrator | Sequences steps and approvals for release and delivery orders. | BUILT (P21) |
| K08 | Truck and Slot Coordinator | Trucks and slot windows against clocks and priorities. | BUILT (P23) |
| K09 | Duplicate-Document Shield | Duplicate, reused or altered documents. | BUILT (P14) |
| K10 | Regulation Change Radar | Rule changes and temporary measures and their effect on open cases. | BUILT (P18) |
| K11 | Parallel Permit Scheduler | Concurrent permit steps to minimise elapsed time. | BUILT (P21) |
| K12 | Essential-Goods Priority Advisor | Priority handling per recorded rules. | BUILT (P23) |
| K13 | Bonded & Transit Checker | Conditions for bonded and transit movements. | BUILT (P17) |
| K14 | Bilingual Intake | Arabic and English documents, normalised text and numerals. | BUILT (P14) |
| K15 | Cost and Token Governor | Enforces and reports per-case budgets. | IMPLEMENTED (P19) |
| K16 | Calibrated Confidence Report | Coverage-calibrated confidence with labelled basis. | BUILT (P26) |
| K17 | Decision Replay Viewer | Replays any Decision from recorded evidence. | IMPLEMENTED (P19) |
| K18 | Provable Compliance Certificate | Verifiable statement of checks passed. | IMPLEMENTED (P19) |
| K19 | Governance Report Generator | Governance and control-mapping reports. | IMPLEMENTED (P19) |
| K20 | Resilience Report | Exposure and options under disruption scenarios. | BUILT (P22) |
| K21 | TBML Red-Flags | Trade-based money laundering indicators. | BUILT (P26) |
| K22 | AEO Coach | Readiness against registered authorised-economic-operator criteria. | IMPLEMENTED (P20) |
| L01 | Freight Invoice Audit | Invoices against quotes, tariffs and evidence. View: read-only Decision card present; full interactive view remains post-candidate. | BUILT (P16), view-documented |
| L02 | Landed Cost Estimator | Landed cost from recorded components, labelled assumptions. View: read-only Decision card present; full interactive view remains post-candidate. | BUILT (P16), view-documented |
| L03 | Incoterms Impact Checker | Which party bears which cost and risk under the declared Incoterms. | BUILT (P24) |
| L04 | Insurance Coverage Gap | Exposure against recorded cover. | BUILT (P24) |
| L05 | Cold-Chain Excursion Risk | Temperature-excursion risk vs route, timing and readings. | BUILT (P25) |
| L06 | Duty Cash-Flow & Instalment Planner | Duty payments and permitted instalments vs cash constraints. | BUILT (P25) |
| L07 | Stock-Cover vs ETA | Stock cover against arrival and clearance time. | BUILT (P24) |
| L08 | Container Return Planner | Empty returns vs free time and charges. | BUILT (P23) |
| L09 | Quote Normalizer | Carrier and forwarder quotes normalised to comparable terms. | BUILT (P24) |
| L10 | Cost-to-Serve Ledger | Cost attributed to cases and customers with evidence. | BUILT (P25) |

Reference: [capability reference](docs/reference/capabilities.md).

## 8 Trust model

Evidence or abstain: a Decision is produced only from verified facts with labels; otherwise the capability returns ABSTAIN, HOLD or ESCALATE.

A person decides before any irreversible action.

Label legend: [label reference](docs/reference/labels.md).

| Label | Meaning |
|---|---|
| OFFICIAL | Taken from an official source with a recorded licence. |
| DERIVED | Computed from OFFICIAL data under a declared rule. |
| SECONDARY | From a secondary or unverified official source. |
| SIMULATED_RULE | Result of a simulation overlay; never an ALLOW basis. |
| SYNTHETIC | Generated for testing or demonstration; never real data. |
| ASSUMPTION | Design parameter, not yet measured or confirmed. |
| UNVERIFIED | Not yet verified against an official source. |

Claims versus reality (from `claims/register.json`):

| Claim | Wording | Type | Evidence | Label |
|---|---|---|---|---|
| CLM-A-01 | Outputs are advisory pre-checks based on the listed sources and labels. | FUNCTIONAL | T-ARC-0006 | DERIVED |
| CLM-A-02 | A person decides before any irreversible action. | FUNCTIONAL | T-ARC-0006 | DERIVED |
| CLM-A-03 | Every Decision records the date of evaluation and the exact versions of the rule packs, sources and capabilities it used. | FUNCTIONAL | T-ARC-0001, T-ARC-0006 | DERIVED |
| CLM-A-04 | Evidence records are hash-chained and can be verified offline with the standalone verifier. | FUNCTIONAL | T-ARC-0006, T-ARC-0020 | DERIVED |
| CLM-A-05 | Test data is SYNTHETIC unless a record states another origin. | FUNCTIONAL | T-ARC-0006 | DERIVED |
| CLM-A-06 | Probabilistic outputs state their basis; coverage figures are marginal coverage under exchangeability on the named calibration data and say nothing about real data. | STATISTICAL | T-CLM-0034 | DERIVED |
| CLM-A-07 | Solver results hold relative to the encoded model. | SOLVER | T-CLM-0035 | DERIVED |
| CLM-A-08 | Reference data older than its maximum age cannot support an ALLOW. | FUNCTIONAL | T-ARC-0110, T-ARC-0122 | DERIVED |
| CLM-A-09 | The product does not provide legal advice or customs advice. | FUNCTIONAL | T-ARC-0003 | DERIVED |
| CLM-A-10 | The residual-risk report lists risks, controls and acceptance status; it makes no claim of compliance, certification or conformity. | FUNCTIONAL | T-CLM-0062 | DERIVED |
| CLM-A-11 | Level labels describe an engineering target, not a present claim. | FUNCTIONAL | T-CLM-0046 | DERIVED |

Known limits and planned work (from `docs/planned-work.toml`):

| Id | Kind | Statement | Register id |
|---|---|---|---|
| PW-01 | PLANNED | Extended static analysis with additional development-time tools after a licence review. | RSK-J-12 |
| PW-02 | PLANNED | Real rule packs written with the Pack Authoring Kit; the product ships SYNTHETIC packs. | D-41 |
| PW-03 | PLANNED | Reading of scanned documents through an optional local engine subject to owner verification. | D-40 |
| PW-04 | LIMIT | The dual-use control list source is not yet selected. | D-39 |

## 9 Build Progress

| Phase | Name | Status |
|---|---|---|
| P01 | Risk management system | ✓ November 2026 |
| P02 | Source Registry and data governance | ✓ November 2026 |
| P03 | Kernel contracts | ✓ November 2026 |
| P04 | Persistence and tenancy baseline | ✓ November 2026 |
| P05 | Evidence Ledger | ✓ November 2026 |
| P06 | Rule Engine | ✓ November 2026 |
| P07 | Orchestration and containment | ✓ November 2026 |
| P08 | Model Gateway and Extract stage | ✓ November 2026 |
| P09 | Synthetic data and bench | ✓ November 2026 |
| P10 | API foundation, observability and Budget Governor | ✓ November 2026 |
| P11 | Security and tenancy completion | ✓ November 2026 |
| P12 | Packaging and operations | ✓ November 2026 |
| P13 | Capability support library | ✓ November 2026 |
| P14 | Intake | ✓ November 2026 |
| P15 | Valuation and classification | ✓ November 2026 |
| P16 | Clocks, charges and landed cost | ✓ November 2026 |
| P17 | Screening, credentials and transit | ✓ November 2026 |
| P18 | Rule change and simulation | ✓ November 2026 |
| P19 | Evidence and governance | ✓ November 2026 |
| P20 | Audit readiness | ✓ November 2026 |
| P21 | Release planning | ✓ December 2026 |
| P22 | Disruption response | ✓ December 2026 |
| P23 | Yard and priority operations | ✓ December 2026 |
| P24 | Trade terms, insurance, stock and quotations | ✓ December 2026 |
| P25 | Cold chain, cash and cost ledger | ✓ December 2026 |
| P26 | Red flags, confidence and red team | ✓ December 2026 |
| P27 | Views and demonstration | ✓ December 2026 |
| P28 | Full-system verification | ✓ December 2026 |
| P29 | Security and supply-chain audit | ✓ December 2026 |
| P30 | Architecture-conformance and claims audit | ✓ December 2026 |
| P31 | Documentation | ✓ December 2026 |
| P32 | Release | ✓ December 2026 |
| P33 | Mechanical Consistency Closure | ✓ December 2026 |
| P34 | Root-Level Verification Systems | ✓ December 2026 |
| P35 | Applied Hardening Modules | ✓ December 2026 |
| P36 | Final Triple Audit and Release Lock | ✓ December 2026 |
| P37 | Live Interfaces and Core Exceptional Features | ✓ December 2026 |
| P38 | Applied Capabilities and Integration | ✓ December 2026 |
| P39 | Dashboard, Demo Kit and Documentation Elevation | ✓ December 2026 |
| P40 | Final Comprehensive Audit, Defect Closure and Release Lock | ✓ December 2026 |

## 10 Quality gates

47 gates are catalogued in `tools/gate/catalogue.toml`; each has a violation fixture and a clean fixture exercised by the selftest gate. Cadence Q runs on every change, P at every phase end. Tests: [test-house index](test-house/INDEX.md).

| Gate | Cadence | Active from |
|---|---|---|
| a11y | P | P27 |
| arch | QP | P03 |
| audit | P | P29 |
| chain | P | P00 |
| chaos | P | P10 |
| claims | P | P30 |
| containment | P | P07 |
| contract | P | P03 |
| data | P | P02 |
| deps | P | P00 |
| differential | P | P06 |
| directive | P | P00 |
| docs | P | P00 |
| e2e | P | P09 |
| eval | P | P08 |
| fixscope | P | P28 |
| format | QP | P00 |
| fuzz | P | P07 |
| generated-files | P | P03 |
| hygiene | P | P00 |
| image | P | P12 |
| index | P | P00 |
| integration | P | P04 |
| isolation | QP | P34 |
| labels | P | P02 |
| leakage | P | P11 |
| license | P | P00 |
| lint | QP | P00 |
| metamorphic | P | P06 |
| migration | P | P04 |
| mutation | P | P03 |
| packverify | QP | P34 |
| perf | P | P06 |
| property | P | P03 |
| protect | P | P00 |
| replay | P | P05 |
| restore | P | P12 |
| risk | P | P01 |
| scope | P | P00 |
| secrets | P | P00 |
| security | P | P00 |
| selftest | P | P00 |
| soak | P | P28 |
| state | P | P00 |
| trace | P | P09 |
| types | QP | P00 |
| unit | QP | P00 |

## 11 Requirements and standards conformance

Each stated requirement (PR-01 to PR-17) and each engineering standard of Part 4 named in a test header, with the number of tests that name it and the earliest test ids.

| Requirement or standard | Tests | Earliest test ids |
|---|---|---|
| PR-01 | 47 | T-F01-0001, T-F01-0002, T-F01-0003 |
| PR-02 | 105 | T-F01-0001, T-F01-0002, T-F01-0003 |
| PR-03 | 88 | T-EVI-0001, T-EVI-0002, T-EVI-0003 |
| PR-04 | 44 | T-EVI-0002, T-EVI-0003, T-EVI-0008 |
| PR-05 | 14 | T-EVI-0012, T-F06-0001, T-F06-0006 |
| PR-06 | 95 | T-EVI-0011, T-F06-0303, T-K15-0011 |
| PR-07 | 17 | T-EVI-0004, T-K19-0001, T-K19-0002 |
| PR-08 | 2 | T-K19-0001, T-K19-0003 |
| PR-09 | 12 | T-BCH-0003, T-BCH-0006, T-BCH-0012 |
| PR-10 | 0 | none named |
| PR-11 | 50 | T-BCH-0007, T-BCH-0008, T-INT-0001 |
| PR-12 | 4 | T-F06-0501, T-K15-0303, T-K18-0109 |
| PR-13 | 28 | T-EVI-0005, T-EVI-0011, T-K14-0503 |
| PR-14 | 0 | none named |
| PR-15 | 5 | T-EVI-0010, T-K15-0001, T-K15-0003 |
| PR-16 | 66 | T-EVI-0009, T-EVI-0012, T-F01-0001 |
| PR-17 | 2 | T-SYS-0192, T-SYS-0193 |
| Part 4 §4.12 | 20 | T-GATE-0015, T-GATE-0016, T-GATE-0017 |
| Part 4 §4.13 | 26 | T-A11Y-0001, T-A11Y-0002, T-A11Y-0003 |
| Part 4 §4.14 | 1 | T-RUL-0072 |
| Part 4 §4.3 | 7 | T-GATE-0001, T-GATE-0002, T-GATE-0003 |
| Part 4 §4.4 | 6 | T-KRN-0004, T-KRN-0005, T-KRN-0006 |
| Part 4 §4.5 | 7 | T-DB-0045, T-DB-0074, T-DB-0075 |
| Part 4 §4.6 | 1 | T-API-0073 |

## 12 Data, security and licence

Test data is SYNTHETIC unless a record states another origin.

Security and isolation model: every tenant-scoped request presents an opaque bearer credential (or a signed session cookie). The tenant and the role are derived from the verified credential only, never from a request field, header or path parameter, and role boundaries are enforced server-side. A foreign resource and a missing resource answer with the same status, body and timing class, and every error is an RFC 9457 problem-details object. Cross-tenant isolation is verified by the isolation gate.

Operational constraints: extraction is the only model-backed stage and runs tool-less and secret-less; evaluation is deterministic over recorded facts at an explicit evaluation time; reference data older than its maximum age cannot support an ALLOW; per-case budgets and autonomy limits are enforced by the Budget Governor, and the deployment freeze stops tenant mutations while set. See the runbook: [docs/runbook.md](docs/runbook.md).

Data, labels and licences: [docs/data-and-license.md](docs/data-and-license.md).
Security summary: [docs/security.md](docs/security.md).
Residual-risk report: [risk-management/reports/residual-risk.md](risk-management/reports/residual-risk.md).

Residual risks are listed in the register with their scores, controls and acceptance status. Scores are estimates made with the stated scales and are not measurements. This statement makes no claim of compliance, certification or conformity with any standard or regulation.

Licence: proprietary, all rights reserved. See [LICENSE](LICENSE) and [NOTICE](NOTICE).

## 13 Usage guide and version

Usage guide: [docs/guide/usage-guide.md](docs/guide/usage-guide.md) (printed form: [usage-guide.pdf](docs/guide/usage-guide.pdf)).

Quick start: with Git, the `uv` package manager and Python 3.14, install from the lock file with `uv sync --frozen --extra dev`, start the demo stack with `uv run python -m tools.docs.stack rb-01-start-stop`, run the canary case with `uv run python -m tools.docs.stack rb-08-canary`, and verify a case bundle with `uv run python -m tools.docs.stack rb-06-exit`. Steps, expected lines and the time budget: [quickstart](docs/guide/quickstart.md).

Candidate status: this release is a Candidate. The live demo, the demo kit and the operational dashboard run on SYNTHETIC demonstration data with per-metric freshness flags; the level label describes an engineering target, not a present claim; the product does not provide legal advice or customs advice.

Version 1, December 2026.
## 14 Operational Surface (Candidate)

All interfaces listed below are live and run exclusively on SYNTHETIC demonstration data. No production claim is made. Freshness flags are present on every metric.

### Primary Control Surfaces

<div align="center">

| Interface | Status | Direct Access | Scope | Data Mode |
|-----------|--------|---------------|-------|-----------|
| **Agent Observatory** | Live | [Launch Observatory](https://evidence-grounded-control-tower.onrender.com/observatory) | Step timeline · Merkle root · Inclusion proofs · Live + fallback stream | SYNTHETIC |
| **Operational Dashboard** | Live | [Launch Dashboard](https://evidence-grounded-control-tower.onrender.com/dashboard) | Agent status · Resilience Index · Budget envelope · Evidence ledger summary | SYNTHETIC |

</div>

### Navigation Targets

| View | Route | Purpose | Data Mode |
|------|-------|---------|-----------|
| Board | [/](https://evidence-grounded-control-tower.onrender.com/) | Primary operational board | SYNTHETIC |
| Human Gate | [/gate](https://evidence-grounded-control-tower.onrender.com/gate) | Human review and decision gate | SYNTHETIC |
| Workload | [/workload](https://evidence-grounded-control-tower.onrender.com/workload) | Current and projected workload | SYNTHETIC |
| Passport | [/passport](https://evidence-grounded-control-tower.onrender.com/passport) | Identity, credentials and clearance | SYNTHETIC |
| Memory | [/memory](https://evidence-grounded-control-tower.onrender.com/memory) | Agent and system memory state | SYNTHETIC |
| Simulation | [/simulation](https://evidence-grounded-control-tower.onrender.com/simulation) | Controlled simulation environment | SYNTHETIC |
| Autonomy | [/autonomy](https://evidence-grounded-control-tower.onrender.com/autonomy) | Autonomy mode and constraints | SYNTHETIC |
| Capabilities | [/capabilities](https://evidence-grounded-control-tower.onrender.com/capabilities) | Registered capabilities inventory | SYNTHETIC |
| API Documentation | [/api-docs](https://evidence-grounded-control-tower.onrender.com/api-docs) | Interactive OpenAPI surface | SYNTHETIC |

A SYNTHETIC operator token can be issued for Swagger testing of the protected API routes.
A SYNTHETIC operator token for Swagger testing of protected routes is obtained from POST /api/v1/auth/issue-synthetic-token.

### Supporting Artifacts

- Demo Kit (pinned SYNTHETIC tour): [docs/demo/README.md](docs/demo/README.md)
- Routing diagnosis: [docs/operations/view-routing-diagnosis.md](docs/operations/view-routing-diagnosis.md)
- Health endpoint: [`/api/v1/health`](https://evidence-grounded-control-tower.onrender.com/api/v1/health)

> All links are Candidate. They remain under continuous verification. Any future video or external recording will be added to this section under a dedicated **Recorded Demonstrations** subsection.

### Future Roadmap (Post-Candidate)

#### 1. Runtime Temporal-Logic Monitors

Continuous formal monitors attached directly to the Evidence Ledger that evaluate temporal properties on every case transition in real time. Any violation fails closed, records a sealed evidence entry and raises an immediate operator alert. The monitors are themselves evidence-bound and can be verified offline against the ledger root.

#### 2. Deterministic Cryptographic Replay Certificate

A compact, signed certificate that proves an entire case history can be deterministically replayed from the ledger root with zero ambiguity. The certificate is generated only after a successful full replay, binds every step hash and can be verified offline by a standalone kernel-free tool.

#### 3. Provenance Graph with Inclusion Proofs

A cryptographically queryable provenance graph spanning all facts, decisions and human-gate actions. Any subgraph can be accompanied by a Merkle inclusion proof that is verified against the current ledger root, enabling selective and offline-provable disclosure.

#### 4. Multi-Party Evidence Witnessing

Threshold signatures from multiple independent parties that jointly witness critical ledger roots and human-gate decisions. The threshold is configurable, the witnessing is recorded as evidence and the scheme remains compatible with the existing single-operator model.

#### 5. Evidence-Linked Chaos Campaigns

Controlled fault-injection campaigns whose every injection, detection and recovery is recorded as sealed evidence in the ledger. Each campaign produces quantitative resilience bounds that are themselves evidence-bound and can be re-verified offline.

#### 6. Quantitative Continuous Resilience Scoring

A live adversarial resilience score computed from chaos results, shadow executions and formal monitors. The score is continuously updated, bound to the ledger root and fails closed when it drops below a declared threshold.

#### 7. Formal Capability Contracts

Machine-checked pre-conditions, post-conditions and invariants for every capability, expanded with metamorphic and property-based testing. Contract violations fail closed and are recorded as evidence, raising the assurance level of the entire capability set.

#### 8. Human-Gate Formalization and Audit Export

The human gate is formalized as an explicit state machine whose every transition is evidence-recorded. A self-contained offline audit pack containing selective-disclosure proofs, provenance subgraph and formal-check summaries can be generated and verified without network access.

#### 9. Evidence-Bound Differential Testing

Continuous differential testing against an independent reference implementation. Every discrepancy is recorded as sealed evidence, automatically classified and fails closed when the divergence exceeds a declared bound.

#### 10. Shadow Execution and Formal Runtime Monitoring

Parallel shadow execution of critical paths with formal runtime monitors that compare live and shadow results in real time. Any divergence fails closed, records evidence and can be replayed offline for root-cause analysis.

## Author

AI Architect Amin Azimi - End to End System Development & Business Challenge
Azimi Innovation Lab
Project: Evidence-Grounded Control Tower
Version 1, December 2026