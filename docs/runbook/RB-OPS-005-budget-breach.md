# Runbook: Per-Case Budget Breach

**ID:** RB-OPS-005
**Trigger:** A case emits `BUDGET_EXCEEDED` or the governor records an ABSTAIN due to budget breach.

## Trigger

The kernel governor (capability K15) detects that a case has reached or exceeded
one of its budget limits (max_model_calls, max_tokens, max_wall_time_seconds,
max_tool_calls, or max_workflow_steps).

## Owner action

1. Identify the case by case_id from the governor ledger record.
2. Determine which limit was breached and by how much.

## Steps

1. Retrieve the case evidence ledger: `GET /api/v1/cases/{case_id}/ledger`.
2. Identify the last governor record and the breach reason code.
3. If the case is valuable and the breach was due to an unexpectedly large document:
   a. Increase the per-case budget for the tenant via `PATCH /api/v1/tenants/{tenant_id}/config`.
   b. Re-run the case: `POST /api/v1/cases/{case_id}/retry`.
4. If the breach was due to a runaway workflow: investigate the capability
   that consumed the budget. File a defect report.
5. If the case is complete enough for a partial decision: a human reviewer may
   issue an override with justification and an explanation of the partial evidence.
6. Record the override via the human-gate endpoint with explicit reason.

## Verification

- The case ledger shows a Decision record (or an authorised override).
- The budget configuration is updated for future cases if warranted.

## Ledger record

The governor writes a `type=BUDGET_BREACH` record automatically.
Any override writes a `type=HUMAN_OVERRIDE` record.
