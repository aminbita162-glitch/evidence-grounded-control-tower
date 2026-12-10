"""Independent reference for the K01 core name-matching rule (ELEV-12 Item 12).

A minimal, pure-Python reference used by the differential test house
to cross-check the production screening decision on SYNTHETIC
fixtures.  The reference applies the core rule at exact-match fidelity:
a party name is a list hit when its casefolded form equals a listed
entry name, and a case with a hit is HOLD while a case without one is
ALLOW.  This module is test material: nothing outside ``test-house/``
imports it.

Spec: ELEV-12 Item 12; Part 5 K01.
"""

from __future__ import annotations

from collections.abc import Sequence

__all__ = [
    "REFERENCE_VERSION",
    "reference_hit",
    "reference_decision",
]

#: Version of the reference implementation.
REFERENCE_VERSION = "ref/k01-core/v1"

#: The decision a hit produces.
_HIT_DECISION = "HOLD"

#: The decision a clean case produces.
_CLEAR_DECISION = "ALLOW"


def reference_hit(name: str, listed: Sequence[str]) -> bool:
    """Return True when the casefolded name equals a listed entry.

    Args:
        name: The party name to check.
        listed: The listed entry names.

    Returns:
        True on an exact case-insensitive match; False otherwise.
    """
    folded = name.casefold()
    return any(folded == entry.casefold() for entry in listed)


def reference_decision(hits: int) -> str:
    """Return the reference decision for a hit count.

    Args:
        hits: The number of list hits the reference counted.

    Returns:
        ``HOLD`` when at least one hit was counted, ``ALLOW``
        otherwise.
    """
    return _HIT_DECISION if hits > 0 else _CLEAR_DECISION
