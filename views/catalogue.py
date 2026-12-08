"""Text catalogue for the Control Tower views (P27-T02).

One text catalogue (English) that also holds the role display names of
Part 3 §3.9 and shows each beside its role id.  Provides logical layout
properties so a right-to-left locale lays out correctly.

Spec: Part 3 §3.9, §3.17; P27-T02.
"""

from __future__ import annotations

__all__ = [
    "ROLE_DISPLAY_NAMES",
    "TEXTS",
    "ADVISORY_FOOTER",
    "STATE_CODES",
    "t",
]


#: Role id to display name mapping (Part 3 §3.9, decision D-38).
ROLE_DISPLAY_NAMES: dict[str, str] = {
    "ROLE-MANAGER": "Conductor",
    "ROLE-INTAKE": "Reader",
    "ROLE-COMPLIANCE": "Verifier",
    "ROLE-LOGISTICS": "Estimator",
    "ROLE-PLANNER": "Planner",
    "ROLE-RISK": "Sentinel",
}


#: Stable state codes for the four states (Part 4 §4.13).
STATE_CODES: dict[str, str] = {
    "empty": "EMPTY",
    "loading": "LOADING",
    "error": "ERROR",
    "blocked": "BLOCKED",
}


#: The advisory footer text.
ADVISORY_FOOTER: str = "Outputs are advisory pre-checks based on the listed sources and labels."


#: The text catalogue (English).
TEXTS: dict[str, str] = {
    "app.title": "Customs & Transit Control Tower",
    "app.subtitle": "Evidence-grounded advisory pre-checks",
    "nav.board": "Board",
    "nav.gate": "Human Gate",
    "nav.workload": "Workload",
    "nav.passport": "Passport",
    "nav.memory": "Memory",
    "nav.simulation": "Simulation",
    "nav.autonomy": "Autonomy",
    "nav.capabilities": "Capabilities",
    "nav.api-docs": "API Docs",
    "state.empty": "No data available",
    "state.loading": "Loading...",
    "state.error": "An error occurred",
    "state.blocked": "Access blocked",
    "label.synthetic": "SYNTHETIC",
    "label.official": "OFFICIAL",
    "label.derived": "DERIVED",
    "label.secondary": "SECONDARY",
    "label.simulated": "SIMULATED",
    "label.assumption": "ASSUMPTION",
    "label.unverified": "UNVERIFIED",
    "label.calibrated_synthetic": "CALIBRATED_SYNTHETIC",
    "label.validated_tenant": "VALIDATED_TENANT",
    "decision.ALLOW": "ALLOW",
    "decision.HOLD": "HOLD",
    "decision.ABSTAIN": "ABSTAIN",
    "decision.ESCALATE": "ESCALATE",
    "action.approve": "Approve",
    "action.reject": "Reject",
    "action.override": "Override",
    "confirmation.title": "Confirm action",
    "confirmation.proposal_hash": "Proposal hash:",
    "footer.advisory": ADVISORY_FOOTER,
    "synthetic.banner": "SYNTHETIC data — advisory pre-checks only",
}


def t(key: str) -> str:
    """Return the text for *key* from the catalogue."""
    return TEXTS.get(key, key)
