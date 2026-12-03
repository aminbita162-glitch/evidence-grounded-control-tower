# Runbook: Security Vulnerability Detected

**ID:** RB-OPS-007
**Trigger:** pip-audit, trivy, gitleaks, or bandit finds a new vulnerability, or a vulnerability is reported externally.

## Trigger

A dependency vulnerability is flagged by pip-audit or trivy, a secret is flagged
by gitleaks, a bandit finding is new and high-severity, or an external reporter
discloses a vulnerability.

## Owner action

1. Assess severity immediately (Critical or High: same-day response; Medium or Low:
   scheduled response within 7 days).
2. For Critical/High: notify affected tenants within the security SLA window.

## Steps

1. For a dependency vulnerability:
   a. Identify the vulnerable dependency and version.
   b. Check whether a patched version exists: `uv pip install --dry-run <dep>==<safe-version>`.
   c. Update `pyproject.toml` and `uv.lock`; run the full gate suite.
   d. If no patched version exists: add a pip-audit suppress entry with an expiry
      date and a justification; treat as a risk acceptance.
2. For a secret in git history:
   a. Revoke the secret immediately in the provider console.
   b. Rewrite history using git-filter-repo (a force-push requires owner approval).
   c. Rotate all credentials that may have been exposed.
3. For a bandit finding: assess whether it is a true positive; fix the code or
   add a bandit inline ignore comment with a justification.
4. For a container image vulnerability: rebuild the image with a patched base layer.
5. For an external report: acknowledge receipt within 24 hours; follow responsible
   disclosure practices; credit the reporter in NOTICE if they request it.
6. Run the full gate suite on the patched state; confirm all pass.

## Verification

- pip-audit, trivy and gitleaks exit 0 (or the suppression has an expiry).
- Full gate suite passes.

## Ledger record

A `type=SECURITY_FIX` record on the system chain with the CVE or finding id.
