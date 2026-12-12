# Capability Reference

Generated from capability manifests. 40 capabilities. Never edit this file.

Class codes: D deterministic; X model-assisted extraction; P probabilistic; S solver; R report/aggregation; A adversarial; SIM simulation overlay.
Output kinds: DEC contributes to a Decision; ADV advisory; REP report; SIMR simulated result.

| ID | Title | Class | Lead role | Output | Purpose |
|---|---|---|---|---|---|
| F01 | Intake consistency v1.0.0 | X+D | Intake and Extraction | DEC | Graph of facts across documents; contradictions with citations. |
| F02 | Classification Judge v1.0.0 | P+D | Compliance | DEC | Judges declared tariff classification; calibrated candidate set or abstain. View: read-only Decision card present; full interactive view remains post-candidate. |
| F03 | Free-Time Clock & Cost Shield v1.0.0 | D | Logistics and Cost | DEC | Remaining free time and accruing charges per container; actions before charges start. View: read-only Decision card present; full interactive view remains post-candidate. |
| F04 | Regulation Shock Simulator v1.0.0 | SIM+D | Compliance | SIMR | What-if and as-of evaluation under changed rules or dates. |
| F05 | Disruption Replan v1.0.0 | S | Planner | ADV | Solver-verified alternative routes, modes and clearance paths. |
| F06 | Shipment Passport v1.0.0 | R | Manager | REP | Signed, offline-verifiable record of a case. |
| F07 | Charge Control v1.0.0 | D | Logistics and Cost | DEC | Audits charges against tariffs and evidence; dispute dossiers. View: read-only Decision card present; full interactive view remains post-candidate. |
| F08 | Red Customs Officer v1.0.0 | A | Risk and Red-Team | DEC | Adversarial review: tries to falsify Decisions. |
| K01 | Dual-Use & Sanctions Screening v1.0.0 | D | Compliance | DEC | Parties, goods and routes against registered sanction and dual-use lists. |
| K02 | Credential Sentinel v1.0.0 | D | Compliance | DEC | Licenses, permits, certificates and validity windows. |
| K03 | Pre-Audit Reconciliation v1.0.0 | D | Compliance | REP | Reconciles declarations, documents and ledger. |
| K04 | Voluntary Disclosure Navigator v1.0.0 | D+R | Compliance | ADV | Assembles evidence for a voluntary correction. |
| K05 | Valuation Anomaly v1.0.0 | P | Compliance | DEC | Values inconsistent with documents and reference ranges. View: read-only Decision card present; full interactive view remains post-candidate. |
| K06 | FZ-Mainland Planner v1.0.0 | S+D | Planner | ADV | Movements between FZ and mainland regimes with per-step documents. |
| K07 | Release and DO Orchestrator v1.0.0 | S | Planner | ADV | Sequences steps and approvals for release and delivery orders. |
| K08 | Truck and Slot Coordinator v1.0.0 | S | Planner | ADV | Trucks and slot windows against clocks and priorities. |
| K09 | Duplicate-Document Shield v1.0.0 | D | Risk and Red-Team | DEC | Duplicate, reused or altered documents. |
| K10 | Regulation Change Radar v1.0.0 | D | Compliance | ADV | Rule changes and temporary measures and their effect on open cases. |
| K11 | Parallel Permit Scheduler v1.0.0 | S | Planner | ADV | Concurrent permit steps to minimise elapsed time. |
| K12 | Essential-Goods Priority Advisor v1.0.0 | D | Planner | ADV | Priority handling per recorded rules. |
| K13 | Bonded & Transit Checker v1.0.0 | D | Compliance | DEC | Conditions for bonded and transit movements. |
| K14 | Bilingual Intake v1.0.0 | X | Intake and Extraction | ADV | Arabic and English documents, normalised text and numerals. |
| K15 | Cost and Token Governor v1.0.0 | D | Manager | REP | Enforces and reports per-case budgets. |
| K16 | Calibrated Confidence Report v1.0.0 | P | Manager | REP | Coverage-calibrated confidence with labelled basis. |
| K17 | Decision Replay Viewer v1.0.0 | R | Manager | REP | Replays any Decision from recorded evidence. |
| K18 | Provable Compliance Certificate v1.0.0 | R | Manager | REP | Verifiable statement of checks passed. |
| K19 | Governance Report Generator v1.0.0 | R | Manager | REP | Governance and control-mapping reports. |
| K20 | Resilience Report v1.0.0 | S+SIM | Risk and Red-Team | SIMR | Exposure and options under disruption scenarios. |
| K21 | TBML Red-Flags v1.0.0 | D+P | Risk and Red-Team | DEC | Trade-based money laundering indicators. |
| K22 | AEO Coach v1.0.0 | D | Compliance | ADV | Readiness against registered authorised-economic-operator criteria. |
| L01 | Freight Invoice Audit v1.0.0 | D | Logistics and Cost | DEC | Invoices against quotes, tariffs and evidence. View: read-only Decision card present; full interactive view remains post-candidate. |
| L02 | Landed Cost Estimator v1.0.0 | D | Logistics and Cost | ADV | Landed cost from recorded components, labelled assumptions. View: read-only Decision card present; full interactive view remains post-candidate. |
| L03 | Incoterms Impact Checker v1.0.0 | D | Logistics and Cost | ADV | Which party bears which cost and risk under the declared Incoterms. |
| L04 | Insurance Coverage Gap v1.0.0 | D | Logistics and Cost | ADV | Exposure against recorded cover. |
| L05 | Cold-Chain Excursion Risk v1.0.0 | P | Logistics and Cost | ADV | Temperature-excursion risk vs route, timing and readings. |
| L06 | Duty Cash-Flow & Instalment Planner v1.0.0 | S | Logistics and Cost | ADV | Duty payments and permitted instalments vs cash constraints. |
| L07 | Stock-Cover vs ETA v1.0.0 | D | Logistics and Cost | ADV | Stock cover against arrival and clearance time. |
| L08 | Container Return Planner v1.0.0 | S | Planner | ADV | Empty returns vs free time and charges. |
| L09 | Quote Normalizer v1.0.0 | X+D | Logistics and Cost | ADV | Carrier and forwarder quotes normalised to comparable terms. |
| L10 | Cost-to-Serve Ledger v1.0.0 | D | Logistics and Cost | REP | Cost attributed to cases and customers with evidence. |

Count: 40. Source: `capabilities/*/manifest.json`.
