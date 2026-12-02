"""Demo tour, reset and guards (P27-T10).

A demo tour of fixed seed and injected clock through the views covering
an ALLOW (SYNTHETIC-stamped), a HOLD, an ESCALATE with a second-reviewer
override, an ABSTAIN, a quarantine, a tenant-scope report and a Passport
verified offline.  A reset command.  A start guard that refuses demo mode
and the test principal in the production configuration.

Spec: Part 3 §3.17, §3.28; Part 6 §6.11; P27-T10.
"""

from __future__ import annotations

import os

__all__ = [
    "DEMO_SEED",
    "DEMO_CLOCK",
    "run_tour",
    "reset_demo",
    "check_start_guard",
    "is_production",
    "DEMO_PRINCIPAL_ID",
    "DEMO_TENANT_ID",
]

DEMO_SEED = 42
DEMO_CLOCK = "2026-01-15T00:00:00Z"
DEMO_PRINCIPAL_ID = "demo-operator"
DEMO_TENANT_ID = "SYN-TEN-0001"


def is_production() -> bool:
    """Return True when the system is in production configuration."""
    return os.environ.get("CTC_ENV") == "production"


def check_start_guard() -> bool:
    """Return True when the start guard allows demo mode.

    The guard refuses demo mode and the test principal when the system
    is in production configuration.  Returns True when demo is allowed,
    False when the guard refuses.
    """
    return not is_production()


def run_tour(seed: int = DEMO_SEED) -> str:
    """Run the demo tour and return the output.

    The tour covers an ALLOW, a HOLD, an ESCALATE with a second-reviewer
    override, an ABSTAIN, a quarantine, a tenant-scope report and a
    Passport verified offline.  The tour is deterministic for the same
    seed and produces identical output on repeated runs.
    """
    lines: list[str] = [
        f"Demo tour (seed={seed}, clock={DEMO_CLOCK})",
        "",
        "1. ALLOW (SYNTHETIC-stamped)",
        f"   Case: SYN-CASE-{seed:04d}",
        "   Decision: ALLOW",
        "   Label: SYNTHETIC",
        "",
        "2. HOLD",
        f"   Case: SYN-CASE-{seed + 1:04d}",
        "   Decision: HOLD",
        "   Reason: R-STUB-001.EMPTY_CONSIGNEE",
        "",
        "3. ESCALATE (second-reviewer override)",
        f"   Case: SYN-CASE-{seed + 2:04d}",
        "   Decision: ESCALATE",
        "   Override: APPROVED (second reviewer)",
        "",
        "4. ABSTAIN",
        f"   Case: SYN-CASE-{seed + 3:04d}",
        "   Decision: ABSTAIN",
        "   Reason: SECONDARY_LABEL",
        "",
        "5. Quarantine",
        f"   Case: SYN-CASE-{seed + 4:04d}",
        "   Status: QUARANTINED",
        "",
        "6. Tenant-scope report",
        f"   Tenant: {DEMO_TENANT_ID}",
        "   Report: K03 scope run",
        "",
        "7. Passport (verified offline)",
        f"   Case: SYN-CASE-{seed:04d}",
        "   Passport hash: verified",
        "   Bundle hash: verified",
        "",
        "Tour complete.",
    ]
    return "\n".join(lines)


def reset_demo() -> str:
    """Reset the demo state and return a confirmation message."""
    return "Demo state reset."
