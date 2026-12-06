# Tenant Isolation Matrix

Each layer has its own control and its own test (Part 3 §3.24).

| Layer | Control | Test |
|---|---|---|
| Identity | Every API token and session carries exactly one tenant (or none for a platform credential). Tenant is derived from the credential only, never from a request field or path parameter. | `leakage` gate: forged identifiers in body, header, path and token claims |
| Database | PostgreSQL row-level security enabled and forced on every table, with a deny-by-default policy. The application role is not a superuser and cannot alter policies. | `leakage` gate: policy tests run as the application role |
| Application | Repositories take a tenant context object that cannot be constructed without a principal. No unscoped queries. Background jobs run per tenant. | `integration` gate |
| Keys and data | Envelope encryption with one data key per tenant. Destroying a tenant data key makes payloads unrecoverable (crypto-erasure) while chains remain verifiable. | `replay` gate: `--structural` passes after erasure |
| Cache, storage, queues | Names prefixed by tenant; cache keys include the tenant. | `leakage` gate |
| Model context | A Context Pack contains one case of one tenant only. Response caches are tenant-namespaced. Precedent memory (M3) is tenant-scoped. | `leakage` gate |
| Observability | Log records carry tenant id. Metrics do not use tenant as a label. Error messages never reveal other tenants' existence. | `leakage` gate: existence oracles through status codes and timing |
| Configuration | Budgets, rate limits, autonomy policy and pack activation set recorded on the tenant system chain. Region profile enforced by policy as code. | `integration` gate |

## Cross-tenant attack catalog

The leakage suite tests each of these (Part 3 §3.24):
insecure direct object reference on every identifier;
tenant identifier forged in body, header, path and token claims;
confused deputy through background jobs and the outbox;
cache key collision across tenants;
row-level security bypass attempts;
session setting leaking through pooled connections;
existence oracles through status codes, timing and error text;
export, backup and log leakage;
shared model context or response cache;
precedent memory aggregates below the k-threshold.
