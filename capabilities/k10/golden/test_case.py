"""Golden test case for K10 (P18-T03)."""

from __future__ import annotations

from datetime import datetime

from capabilities.k10 import CaseEvaluation, ChangeNotice, PackVersion, RuleEntry, evaluate

EVAL = datetime(2026, 6, 15, 12, 0, 0)


def _make_versions() -> list[PackVersion]:
    r_old = RuleEntry(
        "R-MID",
        "h-old",
        datetime(2020, 1, 1).date(),
        datetime(2026, 5, 31).date(),
        "SYN-SRC-001",
        "DERIVED",
    )
    r_new = RuleEntry(
        "R-MID",
        "h-new",
        datetime(2026, 6, 1).date(),
        datetime(2099, 12, 31).date(),
        "SYN-SRC-001",
        "DERIVED",
    )
    return [
        PackVersion(
            "SYN-K10-PACK",
            "1",
            {"R-MID": r_old},
            datetime(2020, 1, 1).date(),
            datetime(2026, 5, 31).date(),
        ),
        PackVersion(
            "SYN-K10-PACK",
            "2",
            {"R-MID": r_new},
            datetime(2026, 6, 1).date(),
            datetime(2099, 12, 31).date(),
        ),
    ]


def scenario(n: int) -> tuple[list[PackVersion], list[CaseEvaluation], ChangeNotice]:
    """Return a scenario tuple for testing."""
    versions = _make_versions()
    cases = [
        CaseEvaluation(
            f"SYN-CASE-{n}", "SYN-TEN-0001", ["R-MID"], relevant_date=datetime(2026, 7, 1).date()
        )
    ]
    notice = evaluate("SYN-K10-PACK", versions, cases, EVAL)
    return versions, cases, notice


def check_scenario(n: int) -> None:
    """Check that a scenario gives the expected outcome."""
    _, _, notice = scenario(n)
    if notice.reason.value not in ("K10.NOTICE.PROVIDED", "K10.NOTICE.NO_CHANGE"):
        raise ValueError(f"unexpected reason for scenario {n}")
