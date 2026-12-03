# Security Controls

Evidence-Grounded Control Tower — security controls summary.
Source: Part 3 §3.20–§3.25, Part 12.

## Threat model and principles

The system follows a strict containment model (Part 3 §3.20):

1. **Documents are data**: uploaded content never becomes an instruction, a tool
   call, or a policy. Prompt injection from document content is architecturally blocked
   because extraction is the only stage that processes document content via a model,
   and that stage has no tool access and no network access.
2. **Model proposes, never decides**: model outputs are always verified by deterministic
   logic before they take any effect. Irreversible actions require a human gate.
3. **Fail closed**: every error, missing fact, or invalid pack yields ABSTAIN or
   ESCALATE, never ALLOW.

## Control inventory

| Category | Control | Automated check |
|---|---|---|
| Secrets | gitleaks on every push | `gitleaks` gate |
| Dependencies | pip-audit on every CI run | `pip-audit` gate |
| Container | trivy on every image build | `trivy` gate |
| Static analysis | bandit strict on every push | `bandit` gate |
| Prompt injection | Extraction stage: no tools, no network, no system prompt carrying external data | `containment` gate (ARC-10) |
| Tenant isolation | PostgreSQL row-level security, per-tenant data key, namespaced cache | `leakage` gate (ARC-08) |
| Supply chain | Hash-locked `uv.lock`; SBOM generated on every CI run | `sbom` gate |
| Authentication | Bearer tokens scoped to one tenant; no unauthenticated routes except `/health` | `integration` gate |
| Input validation | JSON schema validation on every request body | `integration` gate |
| Audit | Append-only evidence ledger; human actions always recorded | `replay` gate |
| Key management | Envelope encryption; data keys never leave the KMS; per-tenant keys | `replay` gate |
| Data erasure | Crypto-erasure (DEK destruction); structural chain is preserved | `replay` gate (`--structural`) |

## Security SLA

| Severity | Response | Fix |
|---|---|---|
| Critical (CVSS ≥ 9.0) | 24 hours | Same sprint |
| High (CVSS 7.0–8.9) | 48 hours | 7 days |
| Medium (CVSS 4.0–6.9) | 7 days | Next sprint |
| Low (CVSS < 4.0) | 30 days | Backlog |

## Responsible disclosure

Security issues should be reported to the owner privately. See `NOTICE` for
contact information. We follow a 90-day responsible-disclosure window.

## Hardening

- Python `--check-hash` mode enforced by `uv lock --locked` in CI.
- Container runs as a non-root user.
- Filesystem is read-only except for the working directory.
- No debug endpoints or admin UIs in the production image.
