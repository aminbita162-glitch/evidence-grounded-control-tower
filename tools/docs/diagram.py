"""Architecture diagram generator — P31-T02.

Generates docs/architecture/pipeline.txt (ASCII pipeline and role diagram) from
the pipeline definition and role list in Part 3.  The script has no new
dependency; it uses the standard library only.

Output:
  docs/architecture/pipeline.txt  — ASCII diagram
  docs/architecture/pipeline.svg  — SVG diagram (simple, standard-library only)

Invokable as ``python -m tools.docs.diagram``.
Exit codes: 0 success, 1 failure.

Spec: P31-T02.
"""

from __future__ import annotations

import sys
from pathlib import Path

__all__ = [
    "PIPELINE_STAGES",
    "ROLES",
    "generate_ascii_diagram",
    "generate_svg_diagram",
    "main",
]

# ---------------------------------------------------------------------------
# Pipeline and role definitions — from Part 3 §3.2 and §3.9
# ---------------------------------------------------------------------------

PIPELINE_STAGES: list[str] = [
    "Intake",
    "Extract",
    "Facts",
    "Rules",
    "Decision",
    "Evidence",
    "Human Gate",
    "Passport",
]

ROLES: list[tuple[str, str, str]] = [
    ("Manager", "Conductor", "ROLE-MANAGER"),
    ("Intake and Extraction", "Reader", "ROLE-INTAKE"),
    ("Compliance", "Verifier", "ROLE-COMPLIANCE"),
    ("Logistics and Cost", "Estimator", "ROLE-LOGISTICS"),
    ("Planner", "Planner", "ROLE-PLANNER"),
    ("Risk and Red-Team", "Sentinel", "ROLE-RISK"),
]


def generate_ascii_diagram() -> str:
    """Return an ASCII diagram of the pipeline and the six roles."""
    sep = " --> "
    pipeline = sep.join(PIPELINE_STAGES)
    width = max(len(pipeline), 68)
    border = "+" + "-" * (width + 2) + "+"
    title = "KERNEL PIPELINE"
    lines: list[str] = [
        border,
        f"| {title.center(width)} |",
        border,
        f"| {pipeline.center(width)} |",
        border,
        "",
        "ROLES",
        "-----",
    ]
    for role_name, display_name, role_id in ROLES:
        lines.append(f"  {role_id:<20}  {display_name:<18}  ({role_name})")
    lines.append("")
    lines.append(
        "Manager orchestrates the pipeline. Workers are components with typed ports."
    )
    return "\n".join(lines) + "\n"


def generate_svg_diagram() -> str:
    """Return an SVG diagram of the pipeline and the six roles."""
    stage_w, stage_h = 90, 30
    gap = 8
    top = 40
    total_w = len(PIPELINE_STAGES) * (stage_w + gap) - gap + 40
    role_top = top + stage_h + 60
    role_h = 24
    role_gap = 8
    role_w = 160
    total_h = role_top + (len(ROLES)) * (role_h + role_gap) + 40

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="{total_h}">',
        f'  <text x="20" y="24" font-family="monospace" font-size="14" font-weight="bold">'
        "Kernel Pipeline</text>",
    ]
    for idx, stage in enumerate(PIPELINE_STAGES):
        x = 20 + idx * (stage_w + gap)
        parts.append(
            f'  <rect x="{x}" y="{top}" width="{stage_w}" height="{stage_h}" '
            f'fill="#e8f0fe" stroke="#3b82d4" rx="4"/>'
        )
        parts.append(
            f'  <text x="{x + stage_w // 2}" y="{top + 19}" '
            f'font-family="monospace" font-size="11" text-anchor="middle">{stage}</text>'
        )
        if idx < len(PIPELINE_STAGES) - 1:
            ax = x + stage_w
            ay = top + stage_h // 2
            parts.append(
                f'  <line x1="{ax}" y1="{ay}" x2="{ax + gap}" y2="{ay}" '
                f'stroke="#3b82d4" stroke-width="1.5" marker-end="url(#arr)"/>'
            )
    parts.insert(
        1,
        '  <defs><marker id="arr" markerWidth="6" markerHeight="6" '
        'refX="6" refY="3" orient="auto">'
        '<path d="M0,0 L6,3 L0,6 Z" fill="#3b82d4"/></marker></defs>',
    )
    parts.append(
        f'  <text x="20" y="{role_top - 16}" font-family="monospace" '
        'font-size="13" font-weight="bold">Roles</text>'
    )
    for idx, (role_name, display_name, role_id) in enumerate(ROLES):
        y = role_top + idx * (role_h + role_gap)
        parts.append(
            f'  <rect x="20" y="{y}" width="{role_w}" height="{role_h}" '
            f'fill="#f3f0ff" stroke="#7c5cd8" rx="4"/>'
        )
        parts.append(
            f'  <text x="{20 + role_w // 2}" y="{y + 16}" '
            f'font-family="monospace" font-size="10" text-anchor="middle">'
            f'{display_name} ({role_id})</text>'
        )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main() -> int:
    """Entry point: generate diagrams."""
    root = Path(__file__).resolve().parents[2]
    out_dir = root / "docs" / "architecture"
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        ascii_diag = generate_ascii_diagram()
        (out_dir / "pipeline.txt").write_text(ascii_diag, encoding="utf-8")
        svg_diag = generate_svg_diagram()
        (out_dir / "pipeline.svg").write_text(svg_diag, encoding="utf-8")
    except Exception as exc:  # noqa: BLE001
        print(f"diagram: {exc}", file=sys.stderr)
        return 1
    print("diagram: pipeline.txt and pipeline.svg written", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
