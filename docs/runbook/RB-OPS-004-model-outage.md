# Runbook: Model Provider Outage

**ID:** RB-OPS-004
**Trigger:** The model API is unavailable or returning errors above the error-rate threshold.

## Trigger

The model provider returns HTTP 5xx, 429, or is unreachable. The error rate exceeds
5% over a 5-minute window, or the model returns structured errors
above the BUDGET_EXCEEDED threshold.

## Owner action

1. Confirm the outage via the provider's status page and retry once.
2. If confirmed: freeze extraction-stage processing; allow deterministic stages
   (Rules, Decision, Evidence) to continue.

## Steps

1. Check the model provider status page and the API error logs.
2. For transient errors (< 5 minutes): allow the automatic retry policy (3 retries
   with exponential back-off) to run; monitor recovery.
3. For sustained outage (> 5 minutes):
   a. Mark all extraction-stage queue items as HELD.
   b. Alert tenants that intake processing is paused.
   c. Continue serving deterministic queries from the evidence cache.
4. If a model substitution is configured (Part 3 §3.26): activate the alternate
   provider by updating the `model_provider` configuration key.
5. When the outage ends: drain the HELD queue in FIFO order.
6. Verify that queued cases complete successfully and that extraction outputs are
   recorded in the evidence ledger.

## Verification

- Error rate returns to < 1% over a 5-minute window.
- HELD queue depth reaches 0.
- No cases are stuck in extraction without a ledger record.

## Ledger record

A `type=PROVIDER_OUTAGE_START` and `type=PROVIDER_OUTAGE_END` record on the
platform chain.
