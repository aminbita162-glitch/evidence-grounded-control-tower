# Reference Environment

## Hardware

- CPU: Apple Silicon (arm64)
- Memory: 16 GB

## Software

- Python 3.14
- PostgreSQL 18 (ephemeral container)
- Open Policy Agent (Rego)

## Load Profile

- Tenants: 2
- Concurrent cases per tenant: 5
- Mix of capabilities: all 40

## Measured Budgets (P28)

- Deterministic evaluation of 200 facts: p95 < 200 ms
- API read operations: p95 < 300 ms
- Ledger verification (10,000 records): < 5 s
- Replay of a case: < 2 s
- Startup to readiness: < 30 s
