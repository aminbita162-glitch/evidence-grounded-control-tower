"""Live agent observatory view (P37-T01).

Renders the observatory page from the plain-data trace payload built by
``kernel.ledger.replay.observatory_payload``: the ordered steps with
their sequence, name, actor, detail and hash prefix, the Merkle root
over the step record hashes, and one inclusion proof entry per step.
The view imports no kernel module; the trace, the root and the proofs
are replayed and checked by the ledger layer.

Diagnosis of the static-stream limitation: the live route builds its
trace from the fixed list returned by ``synthetic_events`` and no
runtime path connects recorded operations to the page, so capability
invocations made through the live API do not appear as steps. A
per-application event journal is the connection point that closes the
gap for SYNTHETIC-labeled operations.

Spec: Part 3 §3.17; P37-T01.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from views.components import advisory_footer, escape

__all__ = [
    "render_observatory",
    "synthetic_events",
]


def synthetic_events() -> list[dict[str, str]]:
    """Return the SYNTHETIC demonstration agent event stream.

    The live observatory route renders this fixed stream; no runtime
    case, ledger or tenant data ever reaches the page.

    Returns:
        A list of four synthetic agent events with step, actor and
        detail fields, the shape accepted by
        ``kernel.ledger.replay.build_observatory_trace``.
    """
    return [
        {"step": "intake", "actor": "ROLE-INTAKE", "detail": "read document"},
        {"step": "extract", "actor": "ROLE-INTAKE", "detail": "extracted fields"},
        {"step": "rules", "actor": "ROLE-MANAGER", "detail": "rule results"},
        {"step": "decision", "actor": "ROLE-MANAGER", "detail": "decision issued"},
    ]


def _step_str(step: Mapping[str, object], key: str) -> str:
    """Return a step payload field as a display string."""
    value = step.get(key)
    return value if isinstance(value, str) else ""


def _step_int(step: Mapping[str, object], key: str) -> int:
    """Return a step payload field as an integer."""
    value = step.get(key)
    return value if isinstance(value, int) else 0


def render_observatory(payload: Mapping[str, object]) -> str:
    """Render the observatory page from a trace payload.

    Args:
        payload: The payload from
            ``kernel.ledger.replay.observatory_payload`` with the
            ``steps`` list, the ``root`` string and the ``proofs``
            list.

    Returns:
        The observatory page HTML: a step timeline with hash prefixes,
        the Merkle root, one inclusion proof entry per step and the
        advisory footer.
    """

    steps_raw = payload.get("steps")
    root_raw = payload.get("root")
    proofs_raw = payload.get("proofs")
    steps: Sequence[Mapping[str, object]] = steps_raw if isinstance(steps_raw, list) else []
    proofs: Sequence[Mapping[str, object]] = proofs_raw if isinstance(proofs_raw, list) else []
    root = root_raw if isinstance(root_raw, str) else ""

    parts = [
        "<h1>Agent Observatory</h1>",
        '<section class="timeline" aria-label="Agent steps">',
        "<h2>Steps</h2>",
        '<ol class="timeline-list">',
    ]
    for step in steps:
        if not isinstance(step, Mapping):
            continue
        record_hash = _step_str(step, "record_hash")
        parts.append(
            '<li class="timeline-item">'
            f'<span class="seq">{_step_int(step, "seq")}</span> — '
            f'<span class="step">{escape(_step_str(step, "step"))}</span> — '
            f'<span class="actor">{escape(_step_str(step, "actor"))}</span> — '
            f'<span class="detail">{escape(_step_str(step, "detail"))}</span> — '
            f'<span class="hash-prefix">{escape(record_hash[:8])}</span> — '
            f'<a class="proof-link" href="#proof-{_step_int(step, "seq")}">inclusion proof</a>'
            "</li>"
        )
    if not steps:
        parts.append('<li class="timeline-empty">No steps recorded.</li>')
    parts.append("</ol>")
    parts.append("</section>")
    parts.append('<section class="root" aria-label="Merkle root">')
    parts.append("<h2>Root</h2>")
    parts.append(f'<p class="root-hash">{escape(root)}</p>')
    parts.append("</section>")
    parts.append('<section class="proofs" aria-label="Inclusion proofs">')
    parts.append("<h2>Inclusion proofs</h2>")
    for proof in proofs:
        if not isinstance(proof, Mapping):
            continue
        index = proof.get("index")
        path = proof.get("path")
        path_len = len(path) if isinstance(path, list) else 0
        shown_index = index if isinstance(index, int) else 0
        parts.append(
            f'<p class="proof" id="proof-{shown_index}">'
            f"index {shown_index} — path length {path_len}"
            "</p>"
        )
    if not proofs:
        parts.append('<p class="proof-empty">No proofs.</p>')
    parts.append("</section>")
    parts.append(advisory_footer())
    return "".join(parts)
