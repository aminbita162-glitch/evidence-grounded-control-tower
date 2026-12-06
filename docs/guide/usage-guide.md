# Usage guide

Evidence-Grounded Control Tower, version 1. All examples use SYNTHETIC data on the demo stack.

This guide is written for five readers: the operator, the reviewer, the administrator, the
integrator and the pack author. Every worked example is a command that the docs gate runs
against the demo stack; the lines under the command are the output it printed, and the gate
fails when the real output differs. The printed form (`usage-guide.pdf`) is produced from
the same source.

## Contents

1. [Common front matter](#common-front-matter)
2. [Operator guide](#operator-guide)
3. [Reviewer guide](#reviewer-guide)
4. [Administrator guide](#administrator-guide)
5. [Integrator guide](#integrator-guide)
6. [Pack author guide](#pack-author-guide)
7. [Printed form and rules of this guide](#printed-form-and-rules-of-this-guide)

## Common front matter

### What the product is and is not

Outputs are advisory pre-checks based on the listed sources and labels.

A person decides before any irreversible action.

The product does not provide legal advice or customs advice.

It reads case documents, records each fact with its source and label, applies rule packs from
listed sources and returns one Decision per capability with reason codes and cited facts. It
does not file anything with an authority.

### Label legend

Every datum carries one label. The full legend is in [the label reference](../reference/labels.md).

| Label | ALLOW-eligible | Meaning |
|---|---|---|
| OFFICIAL | yes | Taken from an official source with a recorded licence. |
| DERIVED | yes | Computed from OFFICIAL data under a declared rule. |
| SECONDARY | no | From a secondary or unverified official source. |
| SIMULATED_RULE | no | Result of a simulation overlay; never an ALLOW basis. |
| SYNTHETIC | no | Generated for testing or demonstration; never real data. |
| ASSUMPTION | no | Design parameter, not yet measured or confirmed. |
| UNVERIFIED | no | Not yet verified against an official source. |

A derived datum takes the weakest label of its inputs (example G-PA-08). On the demo stack
an ALLOW is stamped SYNTHETIC and is not a basis for real work.

### How to read a Decision

A Decision has an outcome (ALLOW, ABSTAIN, HOLD or ESCALATE), its reason codes, the facts it
cites, the as-of date and the versions of the rule packs, sources and capabilities it used.

Every Decision records the date of evaluation and the exact versions of the rule packs, sources and capabilities it used.

Reason codes are listed in [the reason-code catalogue](../reference/reason-codes.md). HOLD and
ESCALATE come with unblock requirements (O-4).

### The SYNTHETIC banner

Test data is SYNTHETIC unless a record states another origin.

The views show a SYNTHETIC banner while the stack runs on SYNTHETIC data (example G-OP-01).

### Limits and budgets

Each case runs under the per-case limits of the Budget Governor; a case that reaches a limit
stops with the name of the limit. The limits are listed in [RB-10](../runbook/RB-10-limits-budgets.md).

### Glossary and reporting a problem

Terms are defined in [the glossary](../reference/glossary.md). Report a problem to the operator
on duty; the operator follows [the incident checklist](../runbook/RB-09-incident-checklist.md).

## Operator guide

The operator creates cases, adds documents, reads results and handles blocked cases.

### O-1 Sign in and read the board

Sign in with the credential issued by the administrator. The board lists the cases of your
tenant with their status, Decision and label.

#### G-OP-01 Read the board

```text
$ python -m tools.docs.stack g-op-01-board
GET / (board view): 200
SYNTHETIC banner on the board: yes
advisory footer on the board: yes
GET /api/v1/cases: 1 case on page 1
first case label: SYNTHETIC
```

### O-2 Create a case and add documents

Create a case with `POST /api/v1/cases` and an idempotency key, then add documents with
`POST /api/v1/documents/ingest`. A repeated request with the same key returns the same case.

#### G-OP-02 Create a case and add a document

```text
$ python -m tools.docs.stack g-op-02-create-case
POST /api/v1/cases: 200 state CREATED label SYNTHETIC
case id: SYN-CASE- followed by 32 hex digits
repeated request returns the same case: yes
POST /api/v1/documents/ingest: 200 state INGESTED
```

### O-3 Read extraction results and fix missing or conflicting facts

Bilingual intake (K14) reads the documents and records each extracted fact with its source.
Consistency (F01) compares the documents; disagreeing or missing values produce a reason code
instead of an ALLOW. Fix a missing or conflicting value by adding the correct document.

#### G-OP-03 Read intake and consistency results

```text
$ python -m tools.docs.stack g-op-03-extraction
K14 bilingual intake: PROVIDED label SYNTHETIC
F01 consistency decision: ALLOW
F01 reason codes: F01.OK.ALL_AGREE
K14 evidence records: 2
```

### O-4 HOLD, ABSTAIN and ESCALATE and the unblock requirements

HOLD stops the case until a requirement is met; ABSTAIN means the system cannot state a result
from its inputs; ESCALATE sends the case to a reviewer. For HOLD the unblock list names the
smallest set of inputs that clears every active reason.

#### G-OP-04 Read the unblock requirements of a HOLD

```text
$ python -m tools.docs.stack g-op-04-unblock
open items for HOLD: 1
provide FACT SYN-invoice-number for SYN.HOLD.EMPTY_CONSIGNEE, SYN.HOLD.MISSING_INVOICE
open items for ALLOW: 0
```

### O-5 Handle a quarantined case

A quarantined case refuses workflow steps until the administrator releases it. Do not create a
second case to work around a quarantine.

#### G-OP-05 Quarantine and release a case

```text
$ python -m tools.docs.stack g-op-05-quarantine
quarantined case refuses workflow steps: yes
steps accepted after release by the administrator: yes
GET /api/v1/autonomy quarantine list entries: 0
```

### O-6 Run a tenant-scope report

The case list is tenant-scoped: it shows only the cases of your tenant.

#### G-OP-06 Tenant-scope report

```text
$ python -m tools.docs.stack g-op-06-tenant-report
tenants in the operator's report: SYN-TEN-0001
cases of tenant SYN-TEN-0001 in the report of tenant SYN-TEN-0002: 0
```

### O-7 Download a case bundle

A case bundle holds the case records with a manifest (record count, root hash, bundle hash).

#### G-OP-07 Export a case bundle

```text
$ python -m tools.docs.stack g-op-07-bundle
bundle case: SYN-CASE-0042
bundle records: 5
root hash length: 64 hex digits
bundle verifies: yes
```

## Reviewer guide

The reviewer decides at the Human Gate and reads the evidence behind each Decision.

### R-1 The Human Gate queue

The queue lists items waiting for a reviewer, ordered by urgency, severity and age.

#### G-RV-01 Read the Human Gate queue

```text
$ python -m tools.docs.stack g-rv-01-queue
GET /api/v1/gate/queue as reviewer: 200
queue order: urgency, severity, age
items waiting: 0
```

### R-2 Approve and reject with the exact proposal hash

An approval names the exact hash of the proposal it approves; an approval of a changed proposal
is refused. A rejection needs a written justification.

#### G-RV-02 Approve and reject

```text
$ python -m tools.docs.stack g-rv-02-approve-reject
approval of a changed proposal: refused
approval with the exact proposal hash: APPROVE
rejection without justification: refused
rejection with justification: REJECT
```

### R-3 Override with justification and the second-reviewer rule

An override of ESCALATE needs a written justification and a second, different reviewer. The
override is a separate record and does not rewrite the Decision.

#### G-RV-03 Override an ESCALATE

```text
$ python -m tools.docs.stack g-rv-03-override
override with no second reviewer: refused
override with the same reviewer twice: refused
override with a second, different reviewer: OVERRIDE
```

### R-4 The evidence viewer and the timeline

The evidence view lists, for each document, its hash, the output hash, the pack version and
the model calls. The timeline lists the case records by stage.

#### G-RV-04 Read evidence and timeline

```text
$ python -m tools.docs.stack g-rv-04-evidence
evidence records: 2
evidence fields: calls, document_hash, normalization_counts, output_hash, pack_version
timeline stages: Intake
```

### R-5 Verify a Passport offline with the standalone verifier

Evidence records are hash-chained and can be verified offline with the standalone verifier; the verification level (self-attested, witnessed or anchored) states how far the operator has to be trusted.

#### G-RV-05 Verify Passport records offline

```text
$ python -m tools.docs.stack g-rv-05-verify-passport
Passport records: 6
standalone verifier on the Passport records: pass
standalone verifier on an altered copy: fail at record 1
```

### R-6 Reviewer-only indicator details

Screening match details (K01) are shown to reviewers only; other roles are refused.

#### G-RV-06 Reviewer-only details

```text
$ python -m tools.docs.stack g-rv-06-reviewer-only
K01 match details as operator: 403 ROLE_DENIED
K01 match details as reviewer: 404 (role accepted; no such evaluation)
```

### R-7 What a simulation is and is not

A simulation evaluates alternative inputs on a separate SIMULATED chain. Its result is not a
Decision, and it cannot write to the real case chain.

#### G-RV-07 Run a simulation

```text
$ python -m tools.docs.stack g-rv-07-simulation
simulation label: SIMULATED
simulated outcome: ALLOW
simulation result is a Decision: no
write to the real case chain: refused
records on the real case chain: 0
```

## Administrator guide

The administrator manages tenants, autonomy, keys, packs and the operating procedures. The
worked examples G-AD-01 to G-AD-10 are the rehearsals of runbooks RB-01 to RB-10.

### A-1 Tenants, users and roles

The roles are viewer, operator, reviewer, administrator and platform. Every credential belongs
to one tenant, except the platform role; the tenant is taken from the credential, not from the
request body (example G-IN-01).

### A-2 Autonomy levels and quarantine

Autonomy levels are A0, A1 and A2 per capability and tenant; the default is A1 and no level
above A2 exists. Quarantine is shown in O-5.

### A-3 Freeze and lift

A tenant freeze refuses state-changing commands of the tenant (G-AD-07).

### A-4 Pack activation and reference-data freshness

Reference data older than its maximum age cannot support an ALLOW.

Packs are validated before activation (W-7); a tenant feed older than its maximum age is
rejected as STALE (G-IN-07).

### A-5 Budgets and limits

See G-AD-10.

### A-6 Keys: rotation and signing

See G-AD-03 and `docs/key-lifecycle.md`.

### A-7 Backup, restore and exit to a second host

See G-AD-05 and G-AD-06.

### A-8 Crypto-erasure and retention

See G-AD-04.

### A-9 Canary case and objectives

See G-AD-08 and [the operations document](../operations/README.md).

### A-10 Reading the residual-risk report

The residual-risk report lists risks, controls and acceptance status; it makes no claim of compliance, certification or conformity.

It is [the residual-risk report](../../risk-management/reports/residual-risk.md). Read the
scores as estimates made with the stated scales; risks at or above the register threshold
list their owner acceptance or their open status.

### Worked examples G-AD-01 to G-AD-10

#### G-AD-01 Start and stop

Mirrors [RB-01](../runbook/RB-01-start-stop.md).

```text
$ python -m tools.docs.stack rb-01-start-stop
stack: started
GET /api/v1/health: 200
GET /api/v1/ready: 200
stack: stopped
```

#### G-AD-02 Deployment and rollback

Mirrors [RB-02](../runbook/RB-02-deployment-rollback.md).

```text
$ python -m tools.docs.stack rb-02-deploy-rollback
release with a healthy candidate: PROMOTED (CANARY_PASSED)
release with a failing candidate: ROLLED_BACK (CANARY_FAILED)
release over the error budget: ROLLED_BACK (ERROR_BUDGET)
release against a stale digest: refused (RELEASE_PREVIOUS_DIGEST_MISMATCH)
```

#### G-AD-03 Key rotation

Mirrors [RB-03](../runbook/RB-03-key-rotation.md).

```text
$ python -m tools.docs.stack rb-03-key-rotation
new key differs from old key: yes
old key kept for verification: yes
rotation period in days: 90
key history events: rotated
```

#### G-AD-04 Crypto-erasure

Mirrors [RB-04](../runbook/RB-04-crypto-erasure.md).

```text
$ python -m tools.docs.stack rb-04-crypto-erasure
payload readable before erasure: yes
payloads erased: 1
payload after erasure: unreadable
tenant marked erased: yes
```

#### G-AD-05 Restore

Mirrors [RB-05](../runbook/RB-05-restore.md).

```text
$ python -m tools.docs.stack rb-05-restore
records in the backup: 5
restored chain verifies offline: yes
altered backup verifies: no (first broken record 3)
```

#### G-AD-06 Exit to a second host

Mirrors [RB-06](../runbook/RB-06-exit-second-host.md).

```text
$ python -m tools.docs.stack rb-06-exit
export bundle records: 5
second host verifies the bundle: yes
altered bundle verifies: no
```

#### G-AD-07 Freeze and lift

Mirrors [RB-07](../runbook/RB-07-freeze-lift.md).

```text
$ python -m tools.docs.stack rb-07-freeze-lift
command while frozen: refused (ctc.tenant.frozen)
command after lift: accepted
```

#### G-AD-08 Canary and objectives

Mirrors [RB-08](../runbook/RB-08-canary-objectives.md).

```text
$ python -m tools.docs.stack rb-08-canary
canary passed: yes
canary decision: ABSTAIN
canary label: SYNTHETIC
canary interval in seconds: 300
objective availability: met
objective latency_p99: met
objective canary_pass_rate: met
```

#### G-AD-09 Incident checklist

Mirrors [RB-09](../runbook/RB-09-incident-checklist.md).

```text
$ python -m tools.docs.stack rb-09-incident
kill switch fired, commands refused: yes
kill switch lifted, commands accepted: yes
kill switch events recorded: 2
```

#### G-AD-10 Limits and budgets

Mirrors [RB-10](../runbook/RB-10-limits-budgets.md).

```text
$ python -m tools.docs.stack rb-10-limits-budgets
default model calls per case: 20
default tokens per case: 60000
default wall time per case in seconds: 120
default tool calls per case: 50
default workflow steps per case: 200
model calls allowed by the rehearsal budget: 3
fourth model call: refused (max_model_calls)
```

## Integrator guide

The integrator calls the API. Every request carries `Authorization: Bearer <credential>`;
the examples list the request and the response fields that matter.

### I-1 Authentication and tenant scoping

Request: `GET /api/v1/capabilities` without a credential, then
`GET /api/v1/capabilities/K14/result?case_id=<id>` with a credential of another tenant.
A foreign case and a missing case answer with the same status and body.

#### G-IN-01 Credential and tenant scope

```text
$ python -m tools.docs.stack g-in-01-auth
request without credential: 401 AUTH_REQUIRED
foreign tenant reads the case: 404
foreign and missing case give the same body: yes
```

### I-2 The uniform case route and the tenant-scope route

Request: `POST /api/v1/capabilities/K14/invoke` with body `{"facts": {...}}`, then
`GET /api/v1/capabilities/F01/status` and `GET /api/v1/capabilities/F01/result?case_id=<id>`.

#### G-IN-02 Invoke and read a capability

```text
$ python -m tools.docs.stack g-in-02-uniform-route
POST /api/v1/capabilities/K14/invoke: 200 PROVIDED
GET /api/v1/capabilities/F01/status: 200
GET /api/v1/capabilities/F01/result: 200 ALLOW
```

### I-3 Idempotency keys and retries

Request: `POST /api/v1/cases` with body `{"idempotency_key": "SYN-IDEM-0013"}`, sent twice.
Retry with the same key after a timeout; never with a new key.

#### G-IN-03 Retry with an idempotency key

```text
$ python -m tools.docs.stack g-in-03-idempotency
retry with the same key returns the same case: yes
a new key creates a new case: yes
```

### I-4 Pagination and filters

Request: `GET /api/v1/cases?page=1&page_size=2`; the optional `status` parameter filters.

#### G-IN-04 Read one page

```text
$ python -m tools.docs.stack g-in-04-pagination
page fields: items, page, page_size, tenant_id, total
page 1, page size 2
```

### I-5 The status vocabulary

Decision capabilities return a Decision value. Advisory capabilities return a status; the
example prints the statuses of the landed-cost capability L02.

#### G-IN-05 Decision values and statuses

```text
$ python -m tools.docs.stack g-in-05-status-vocabulary
Decision values: ALLOW, ABSTAIN, HOLD, ESCALATE
advisory statuses of L02: PROVIDED, NEEDS_REVIEW, ABSTAINED
```

### I-6 Error documents and the error-code registry

Errors are problem details (`application/problem+json`). Codes are listed in
[the error-code registry](../reference/error-codes.md).

#### G-IN-06 Read a problem document

```text
$ python -m tools.docs.stack g-in-06-problem-details
status: 404
media type: application/problem+json
problem fields: detail, status, title, type
title: Resource Not Found
```

### I-7 Tenant feeds and the feed envelope

A tenant feed is a table batch with an envelope (tenant, source, label, feed type, schema
version, batch id, as-of time, validity window, record count, content hash, origin).

#### G-IN-07 Validate feed batches

```text
$ python -m tools.docs.stack g-in-07-feeds
current batch of the tenant: ACCEPTED
batch older than the maximum age: STALE
batch naming another tenant: NOT_VISIBLE
```

### I-8 Contract versioning and the OpenAPI document

Request: `GET /api/v1/openapi.json`. The reference is in [the API reference](../reference/api.md).

#### G-IN-08 Read the OpenAPI document

```text
$ python -m tools.docs.stack g-in-08-openapi
OpenAPI version: 3.1.0
title: Customs & Transit Control Tower
operations documented: 26
```

### I-9 Offline verification of bundles

Verify an exported bundle with the standalone verifier: the record chain and the Merkle root.

#### G-IN-09 Verify a bundle offline

```text
$ python -m tools.docs.stack g-in-09-offline-bundle
records verify offline: yes
Merkle root equals the manifest root: yes
root check with one record removed: no
```

## Pack author guide

The pack author writes rule packs with the Pack Authoring Kit (`python -m tools.packkit`).
The examples use the SYNTHETIC pack SYN-PACK-0001.

### W-1 What a pack is and why it is data

A pack is a JSON document: manifest, sources, declared label and rules. It holds no code, so it
can be validated, compared and versioned like data.

#### G-PA-01 Validate a pack

```text
$ python -m tools.docs.stack g-pa-01-pack-is-data
pack SYN-PACK-0001 version 1.0.0 validates as data
rules: 1
declared label: SYNTHETIC
```

### W-2 Choosing sources and reading their labels

A pack cannot declare a label stronger than the weakest label of its sources.

#### G-PA-02 Declared label against source labels

```text
$ python -m tools.docs.stack g-pa-02-sources-labels
declared label OFFICIAL over a SYNTHETIC source: refused (PACK_LABEL_CEILING)
declared label SYNTHETIC over a SYNTHETIC source: accepted
```

### W-3 Writing rules with citations and validity windows

Each rule names its source (`citation_source_id`), a locator and its validity window.

#### G-PA-03 Rules without citation or window

```text
$ python -m tools.docs.stack g-pa-03-citations-windows
rule without citation_source_id: refused (PACK_MISSING_FIELD)
rule without valid_to: refused (PACK_MISSING_FIELD)
```

### W-4 Fixtures that fire and do not fire a rule

Each rule needs a fixture that fires it and one that does not; `pack check` names a rule that
lacks one.

#### G-PA-04 Check fixtures

```text
$ python -m tools.docs.stack g-pa-04-fixtures
with a firing and a non-firing fixture:
label ceiling: weakest source label (from 1 sources)
pack check: PASS
exit code: 0
with the firing fixture only:
rule 'SYN-RULE-0001': missing a non-firing fixture
label ceiling: weakest source label (from 1 sources)
pack check: PASS
exit code: 0
```

### W-5 pack check, pack explain and the under-tested report

`pack explain` shows the citation, label and window of one rule; the under-tested report is
the list of missing fixtures that `pack check` prints (G-PA-04).

#### G-PA-05 Explain a rule

```text
$ python -m tools.docs.stack g-pa-05-check-explain
Rule: SYN-RULE-0001
  Citation: SYN-SRC-0001
  Label: SYNTHETIC
  Window: 2026-01-01T00:00:00Z to 2026-12-31T23:59:59Z
exit code: 0
```

### W-6 pack diff, versions and pack simulate

`pack diff` lists outcome changes between two versions; `pack simulate` runs the pack on
SYNTHETIC cases without changing a case chain.

#### G-PA-06 Diff and simulate

```text
$ python -m tools.docs.stack g-pa-06-diff-simulate
No outcome changes.
exit code: 0
Simulating pack SYN-PACK-0001 (no case chain is modified)
exit code: 0
```

### W-7 Provenance and activation

`pack provenance` writes `PROVENANCE.json` with the pack hash; activation uses the recorded
hash.

#### G-PA-07 Write provenance

```text
$ python -m tools.docs.stack g-pa-07-provenance
PROVENANCE.json written to <work>/SYN-PACK-0001/PROVENANCE.json
PROVENANCE.json present: yes
exit code: 0
```

### W-8 Why a pack cannot rise above its sources

The label of a result is the weakest label of its inputs. To close a source the owner records
its verification in the V register; the Pack Authoring Kit never raises a label.

#### G-PA-08 Label ceiling

```text
$ python -m tools.docs.stack g-pa-08-label-ceiling
pack label over OFFICIAL and SYNTHETIC sources: SYNTHETIC
pack label over OFFICIAL and DERIVED sources: DERIVED
SYNTHETIC label can support an ALLOW: no
OFFICIAL label can support an ALLOW: yes
```

## Printed form and rules of this guide

The printed form `usage-guide.pdf` is produced from `usage-guide.html`, which is generated from
this file by `python -m tools.docs.guide`; the HTML is printed to PDF by the browser test tool
of the toolchain with tagged output enabled. `usage-guide.pdf.json` records the hash of the
HTML it was printed from.

Rules: every example runs against the demo stack and its stated output equals the real output;
no example uses real names, companies or identifiers; the guide makes only claims from the
claims register.
