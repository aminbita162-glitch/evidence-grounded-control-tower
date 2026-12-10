"""Assurance Layer — five capabilities (ASSURANCE-LAYER-FIVE).

A1 Proof-Carrying Decisions, A2 Decision Boundary Certificates,
A3 Conformal Abstention, A4 Human-Gate Canary, A5 Bitemporal Time
Machine + Blast Radius.  All data is SYNTHETIC; every capability is
Evidence-Ledger integrated via the existing case-chain append path.
No existing Decision, ledger record or rule-pack version is modified.
"""

from kernel.assurance import ir, proof  # noqa: F401  re-export surface

__all__ = ["ir", "proof"]
