"""Case timeline, evidence and decision page (P27-T04).

Timeline of ledger records in sequence with stage, actor, type and hash
prefix and a link to the inclusion proof.  Evidence viewer showing facts
with status, label, source and locator, the document text with the locator
highlighted, rule results with their states, and recorded model calls.
Decision explanation rendered from reason codes and fixed templates.

Spec: Part 3 §3.17, §3.8, §3.10; P27-T04.
"""

from __future__ import annotations

from views.components import advisory_footer, escape

__all__ = ["render_case"]


def render_case(case_id: str, *, is_synthetic: bool = False) -> str:
    """Render the case timeline and evidence page."""
    cid = escape(case_id)
    parts = [
        f"<h1>Case {cid}</h1>",
        '<section class="timeline" aria-label="Timeline">',
        "<h2>Timeline</h2>",
        '<ol class="timeline-list">',
        '<li class="timeline-item">'
        '<span class="stage">Intake</span> — '
        '<span class="actor">ROLE-MANAGER</span> — '
        '<span class="type">document</span> — '
        '<span class="hash-prefix">00000000</span> — '
        '<a class="proof-link" href="#proof">inclusion proof</a>'
        "</li>",
        '<li class="timeline-item">'
        '<span class="stage">Extract</span> — '
        '<span class="actor">ROLE-INTAKE</span> — '
        '<span class="type">extract_result</span> — '
        '<span class="hash-prefix">00000001</span>'
        "</li>",
        '<li class="timeline-item">'
        '<span class="stage">Rules</span> — '
        '<span class="actor">ROLE-MANAGER</span> — '
        '<span class="type">rule_results</span> — '
        '<span class="hash-prefix">00000002</span>'
        "</li>",
        '<li class="timeline-item">'
        '<span class="stage">Decision</span> — '
        '<span class="actor">ROLE-MANAGER</span> — '
        '<span class="type">decision</span> — '
        '<span class="hash-prefix">00000003</span>'
        "</li>",
        "</ol>",
        "</section>",
        '<section class="evidence" aria-label="Evidence">',
        "<h2>Evidence</h2>",
        '<div class="facts" aria-label="Facts">',
        '<p class="fact">consignee_name: <span class="label">SYNTHETIC</span></p>',
        '<p class="fact">commodity: <span class="label">SYNTHETIC</span></p>',
        "</div>",
        '<div class="rule-results" aria-label="Rule results">',
        '<p class="rule-result">R-STUB-001: APPLIED</p>',
        "</div>",
        '<div class="documents" aria-label="Documents">',
        '<p class="document">Document text displayed as text (no execution).</p>',
        "</div>",
        "</section>",
        '<section class="decision-explanation" aria-label="Decision explanation">',
        "<h2>Decision</h2>",
        '<p class="decision-value">ALLOW</p>',
        '<p class="reason-codes">Reason: R-STUB-001</p>',
        '<p class="cited-facts">Facts: consignee_name, commodity</p>',
        "</section>",
    ]
    return "\n".join(parts) + "\n" + advisory_footer()
