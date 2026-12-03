A person's worth lies in their honesty.
This holds regardless of position, title or role.

# Evidence-Grounded Control Tower

Evidence-grounded advisory pre-checks for customs and transit cases.

## 1 Hero capture

![Burj Khalifa](https://raw.githubusercontent.com/aminbita162-glitch/evidence-grounded-control-tower/main/docs/assets/burj-khalifa-tiny.gif)

Animated capture of a synthetic case moving from creation to its Passport in the interactive API documentation.

SYNTHETIC DATA


## Code Quality

A machine-generated quality report is available at [docs/quality-report.md](docs/quality-report.md).

## 2 Level label

Enterprise Production-Grade Tier 5

Level labels describe an engineering target, not a present claim.

## 3 What it is and is not

| Aspect | Description |
|---|---|
| Is | an advisory pre-check system for customs and transit cases with a verifiable evidence record. |
| Is not | legal advice or customs advice; a filing or declaration system; a replacement for a person's decision. |
| Does | reads case documents; records each fact with its source and label; applies rule packs from listed sources; returns one Decision per capability (ALLOW, ABSTAIN, HOLD, ESCALATE) with reason codes and cited facts; records every Decision in a hash-chained ledger. |
| Does not | file anything with an authority; take an irreversible action without a human gate; use real data in tests. |

The product does not provide legal advice or customs advice.

## 4 Problem and outcome

The problem: customs and transit cases involve many rules, sources and labels, and a wrong advisory output can reach a reviewer or user.

The outcome: each fact is recorded with its source and label, each Decision cites the facts it used, and the evidence record is hash-chained and verifiable offline.

Outputs are advisory pre-checks based on the listed sources and labels.

## 5 Architecture at a glance

The system reads case documents, extracts facts with sources and labels, applies rule packs, and returns Decisions with reason codes and cited facts. Every Decision is recorded in a hash-chained ledger.

## 6 Capabilities

Decision capabilities return ALLOW, ABSTAIN, HOLD or ESCALATE with reason codes and cited facts.
Advisory capabilities return an estimate or its status.
Report capabilities aggregate evidence into a verifiable record.

40 capabilities cover seven groups: Intake, Compliance, Logistics and Cost, Planner,
Risk and Red-Team, Manager, and Assurance.
Full reference: [docs/reference/capabilities.md](docs/reference/capabilities.md).

| ID | Title | Out |
|---|---|---|
| F01 | Consistency Graph | DEC |
| F02 | Classification Judge | DEC |
| F03 | Free-Time Clock & Cost Shield | DEC |
| F04 | Regulation Shock Simulator | SIMR |
| F05 | Disruption Replan | ADV |
| F06 | Shipment Passport | REP |
| F07 | Charge Control | DEC |
| F08 | Red Customs Officer | DEC |
| K01 | Dual-Use & Sanctions Screening | DEC |
| K02 | Credential Sentinel | DEC |
| K03 | Pre-Audit Reconciliation | REP |
| K04 | Voluntary Disclosure Navigator | ADV |
| K05 | Valuation Anomaly | DEC |
| K06 | FZ-Mainland Planner | ADV |
| K07 | Release and DO Orchestrator | ADV |
| K08 | Truck and Slot Coordinator | ADV |
| K09 | Duplicate-Document Shield | DEC |
| K10 | Regulation Change Radar | ADV |
| K11 | Parallel Permit Scheduler | ADV |
| K12 | Essential-Goods Priority Advisor | ADV |
| K13 | Bonded & Transit Checker | DEC |
| K14 | Bilingual Intake | ADV |
| K15 | Cost and Token Governor | REP |
| K16 | Calibrated Confidence Report | REP |
| K17 | Decision Replay Viewer | REP |
| K18 | Provable Compliance Certificate | REP |
| K19 | Governance Report Generator | REP |
| K20 | Resilience Report | SIMR |
| K21 | TBML Red-Flags | DEC |
| K22 | AEO Coach | ADV |
| L01 | Freight Invoice Audit | DEC |
| L02 | Landed Cost Estimator | ADV |
| L03 | Incoterms Impact Checker | ADV |
| L04 | Insurance Coverage Gap | ADV |
| L05 | Cold-Chain Excursion Risk | ADV |
| L06 | Duty Cash-Flow & Instalment Planner | ADV |
| L07 | Stock-Cover vs ETA | ADV |
| L08 | Container Return Planner | ADV |
| L09 | Quote Normalizer | ADV |
| L10 | Cost-to-Serve Ledger | REP |

## 7 Trust model

A person decides before any irreversible action. The system does not take an irreversible action without a human gate.

## 8 Build Progress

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
| P16 | Clock, freight cost and charge control | ✓ November 2026 |
| P17 | Screening, credentials and transit | ✓ November 2026 |
| P18 | Rule change and simulation | ✓ November 2026 |
| P19 | Evidence and governance | ☐ |
| P20 | Audit readiness | ☐ |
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
| P31 | Documentation | ☐ |

## 9 Quality gates

The quality gates run format, lint, type and unit checks at quick cadence, and structural gates at phase cadence. Each gate has a violation fixture and a clean fixture exercised by the selftest gate.

## 10 Requirements and standards conformance

The system uses as a process reference the listed sources and labels. It addresses the requirements of each capability through rule packs and evidence records.

## 11 Data, security and licence

Test data is SYNTHETIC unless a record states another origin.
The product does not provide legal advice or customs advice.

Data model and privacy: [docs/security/data-model.md](docs/security/data-model.md).
Security controls: [docs/security/security-controls.md](docs/security/security-controls.md).
Licence summary: [docs/security/licence-summary.md](docs/security/licence-summary.md).

Residual risks are listed in the register with their scores, controls and acceptance
status. Scores are estimates made with the stated scales and are not measurements.
This statement makes no claim of compliance, certification or conformity with any
standard or regulation.

Licence: proprietary, all rights reserved. See NOTICE.

## 12 Usage guide and version

Usage guide: [docs/guide/usage-guide.md](docs/guide/usage-guide.md).

Version 1, November 2026.

## 13 Author

AI Architect Amin Azimi - End to End System Development & Business Challenge
Azimi Innovation Lab
Project: Evidence-Grounded Control Tower
Version 1, November 2026
