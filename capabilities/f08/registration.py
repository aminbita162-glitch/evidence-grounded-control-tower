"""Register F08 against a Decision and its recorded evidence."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from capabilities.f08 import RedTeamReport, evaluate
from kernel.hashing import domain_hash

CAPABILITY_ID = "F08"


@dataclass(frozen=True, slots=True)
class RedTeamJudge:
    sensitive: bool = False

    def run(
        self,
        decision_ref: str | None,
        *,
        facts: Sequence[dict[str, object]] | None = None,
        pack_versions: Mapping[str, str] | None = None,
        cross_outputs: Mapping[str, str] | None = None,
        seed: str = "",
        resolved_hashes: Sequence[str] | None = None,
        data_origin: str = "SYNTHETIC",
    ) -> tuple[RedTeamReport, dict[str, object]]:
        report = evaluate(
            decision_ref,
            facts=facts,
            pack_versions=pack_versions,
            cross_outputs=cross_outputs,
            seed=seed,
            sensitive=self.sensitive,
            resolved_hashes=resolved_hashes,
            data_origin=data_origin,
        )
        record: dict[str, object] = {
            "capability_id": CAPABILITY_ID,
            "decision_ref": decision_ref or "",
            "output_hash": domain_hash("ctc/payload/v1", report.view("reviewer")),
        }
        return report, record


def register(
    judge: RedTeamJudge | None,
    decision_ref: str | None,
    *,
    facts: Sequence[dict[str, object]] | None = None,
    pack_versions: Mapping[str, str] | None = None,
    cross_outputs: Mapping[str, str] | None = None,
    seed: str = "",
    resolved_hashes: Sequence[str] | None = None,
    data_origin: str = "SYNTHETIC",
) -> tuple[RedTeamReport, dict[str, object]]:
    if judge is not None:
        return judge.run(
            decision_ref,
            facts=facts,
            pack_versions=pack_versions,
            cross_outputs=cross_outputs,
            seed=seed,
            resolved_hashes=resolved_hashes,
            data_origin=data_origin,
        )
    report = evaluate(decision_ref, data_origin=data_origin)
    record: dict[str, object] = {
        "capability_id": CAPABILITY_ID,
        "decision_ref": decision_ref or "",
        "output_hash": domain_hash("ctc/payload/v1", report.view("reviewer")),
    }
    return report, record
