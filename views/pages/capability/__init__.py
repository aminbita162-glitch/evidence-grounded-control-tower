"""Capability pages and registry navigation (P27-T08).

Spec: Part 3 §3.17; P27-T08.
"""

from __future__ import annotations

from views.components import advisory_footer, escape

__all__ = ["render_capabilities", "render_capability_detail", "CAPABILITY_IDS"]


CAPABILITY_IDS: list[str] = [
    "F01",
    "F02",
    "F03",
    "F04",
    "F05",
    "F06",
    "F07",
    "F08",
    "K01",
    "K02",
    "K03",
    "K04",
    "K05",
    "K06",
    "K07",
    "K08",
    "K09",
    "K10",
    "K11",
    "K12",
    "K13",
    "K14",
    "K15",
    "K16",
    "K17",
    "K18",
    "K19",
    "K20",
    "K21",
    "K22",
    "L01",
    "L02",
    "L03",
    "L04",
    "L05",
    "L06",
    "L07",
    "L08",
    "L09",
    "L10",
]


CAP_NAMES: dict[str, str] = {
    "F01": "Intake consistency",
    "F02": "Classification judgement",
    "F03": "Clocks and deadlines",
    "F04": "Rule change simulation",
    "F05": "Disruption response",
    "F06": "Evidence and governance",
    "F07": "Charges and landed cost",
    "F08": "Red customs officer",
    "K01": "Goods screening",
    "K02": "Credential watch",
    "K03": "Scope runs",
    "K04": "Audit findings",
    "K05": "Valuation judgement",
    "K06": "Release planning",
    "K07": "Credential validity",
    "K08": "Yard operations",
    "K09": "Document integrity",
    "K10": "Rule change",
    "K11": "Release sequencing",
    "K12": "Priority operations",
    "K13": "Movement tracking",
    "K14": "Intake",
    "K15": "Budget governor",
    "K16": "Confidence report",
    "K17": "Ledger governance",
    "K18": "Audit trail",
    "K19": "Evidence vault",
    "K20": "Disruption containment",
    "K21": "Counterparty profile",
    "K22": "Audit readiness",
    "L01": "Invoice audit",
    "L02": "Estimate verification",
    "L03": "Trade terms",
    "L04": "Insurance",
    "L05": "Cold chain",
    "L06": "Cash ledger",
    "L07": "Stock positions",
    "L08": "Yard priority",
    "L09": "Quotations",
    "L10": "Cost ledger",
}


CAP_CLASS: dict[str, str] = {
    **{f"F0{i}": "F" for i in range(1, 9)},
    **{f"K{i:02d}": "K" for i in range(1, 23)},
    **{f"L0{i}": "L" for i in range(1, 10)},
    "L10": "L",
}


CAP_OUTPUT_KIND: dict[str, str] = {
    "F01": "interface",
    "F02": "decision",
    "F03": "decision",
    "F04": "decision",
    "F05": "decision",
    "F06": "interface",
    "F07": "decision",
    "F08": "decision",
    "K01": "decision",
    "K02": "interface",
    "K03": "interface",
    "K04": "interface",
    "K05": "decision",
    "K06": "decision",
    "K07": "decision",
    "K08": "decision",
    "K09": "interface",
    "K10": "interface",
    "K11": "decision",
    "K12": "decision",
    "K13": "interface",
    "K14": "interface",
    "K15": "interface",
    "K16": "decision",
    "K17": "interface",
    "K18": "interface",
    "K19": "interface",
    "K20": "decision",
    "K21": "decision",
    "K22": "interface",
    "L01": "decision",
    "L02": "decision",
    "L03": "decision",
    "L04": "decision",
    "L05": "decision",
    "L06": "decision",
    "L07": "decision",
    "L08": "decision",
    "L09": "decision",
    "L10": "decision",
}


def render_capabilities(*, is_synthetic: bool = False) -> str:
    """Render the capability registry page with all 40 capabilities."""
    rows: list[str] = []
    for cap_id in CAPABILITY_IDS:
        name = CAP_NAMES.get(cap_id, cap_id)
        cls = CAP_CLASS.get(cap_id, "")
        kind = CAP_OUTPUT_KIND.get(cap_id, "")
        rows.append(
            f'<tr class="cap-row" data-cap-id="{escape(cap_id)}">'
            f'<td><a href="/capabilities/{escape(cap_id)}">{escape(cap_id)}</a></td>'
            f"<td>{escape(name)}</td><td>{escape(cls)}</td><td>{escape(kind)}</td>"
            "</tr>"
        )
    parts = [
        "<h1>Capabilities</h1>",
        '<table class="cap-table" role="table" aria-label="Capability registry">',
        "<thead><tr><th>ID</th><th>Name</th><th>Class</th><th>Output</th></tr></thead>",
        f"<tbody>{''.join(rows)}</tbody>",
        "</table>",
    ]
    return "\n".join(parts) + "\n" + advisory_footer()


def render_capability_detail(cap_id: str, *, is_synthetic: bool = False) -> str:
    """Render an individual capability page."""
    name = CAP_NAMES.get(cap_id, cap_id)
    cls = CAP_CLASS.get(cap_id, "")
    kind = CAP_OUTPUT_KIND.get(cap_id, "")
    parts = [
        f"<h1>{escape(cap_id)}: {escape(name)}</h1>",
        f"<p>Class: {escape(cls)}</p>",
        f"<p>Output kind: {escape(kind)}</p>",
        '<section class="dod-evidence" aria-label="Definition of Done">',
        "<h2>Definition of Done</h2>",
        "<p>Status: ACTIVE</p>",
        "</section>",
        '<section class="invocation" aria-label="Invocation">',
        "<p>Invoke through the uniform route.</p>",
        f'<a href="/api/v1/capabilities/{escape(cap_id)}/invoke">Invoke {escape(cap_id)}</a>',
        "</section>",
    ]
    return "\n".join(parts) + "\n" + advisory_footer()
