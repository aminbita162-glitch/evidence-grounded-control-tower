"""SYNTHETIC indicator pack, jurisdiction list and calibration for K21."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal

from capabilities.k21 import (
    ALPHA,
    Calibration,
    IndicatorPack,
    JurisdictionList,
    calibrate_threshold,
)
from kernel.hashing import domain_hash

SOURCE_ID = "SRC-SYNTHETIC-K21"
LABEL = "SYNTHETIC"
START = datetime(2026, 12, 1, tzinfo=UTC)

_PACK_HASH = domain_hash("ctc/payload/v1", [SOURCE_ID, "1.0.0", "indicator"])
_LIST_HASH = domain_hash("ctc/payload/v1", [SOURCE_ID, "1.0.0", "jurisdiction"])


def create_pack() -> IndicatorPack:
    return IndicatorPack(
        version_hash=_PACK_HASH,
        label=LABEL,
        source_id=SOURCE_ID,
        starts=START,
        ends=START + timedelta(days=365),
        generic_terms=("goods", "merchandise", "items", "products"),
        circuitous_factor=Decimal("1.5"),
        revision_count=3,
        round_unit=Decimal("10000"),
        freshness_limit_days=30,
    )


def create_list() -> JurisdictionList:
    return JurisdictionList(
        version_hash=_LIST_HASH,
        label=LABEL,
        source_id=SOURCE_ID,
        publication_date=START,
        high_risk=("XR", "XY", "XZ"),
        freshness_limit_days=30,
    )


def create_calibration() -> Calibration:
    import random

    rng = random.Random(42)  # noqa: S311  # nosec B311
    draws = [abs(rng.gauss(0, 1)) for _ in range(600)]
    return calibrate_threshold(draws, pack_hash=_PACK_HASH, source_id=SOURCE_ID, alpha=ALPHA)
