"""Link checks for Markdown documents (P31-T04, P31-T09).

Relative links must name an existing file inside the repository and, when
they carry an anchor into a Markdown file, an existing heading of that file.
Absolute links must use HTTPS and a host from the allowlist of Part 8 §8.2.

Spec: Part 4 §4.8; Part 8 §8.2; P31-T04; P31-T09.
"""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import urlparse

__all__ = ["ALLOWED_HOSTS", "anchors", "check_links"]

#: Hosts a document may link to (Part 8 §8.2 table).
ALLOWED_HOSTS: frozenset[str] = frozenset(
    {
        "pypi.org",
        "files.pythonhosted.org",
        "github.com",
        "api.github.com",
        "objects.githubusercontent.com",
        "codeload.github.com",
        "ghcr.io",
        "evidence-grounded-control-tower.onrender.com",
    }
)

_LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)|!\[[^\]]*\]\(([^)\s]+)\)")
_HEADING_RE = re.compile(r"^#{1,6} (.+)$", re.MULTILINE)
_FENCE_RE = re.compile(r"^```.*?^```", re.MULTILINE | re.DOTALL)


def _slug(text: str) -> str:
    cleaned = re.sub(r"[^a-z0-9 -]", "", text.lower())
    return cleaned.strip().replace(" ", "-")


def anchors(path: Path) -> set[str]:
    """Return the heading anchors of the Markdown file *path*."""
    text = _FENCE_RE.sub("", path.read_text(encoding="utf-8"))
    return {_slug(m.group(1)) for m in _HEADING_RE.finditer(text)}


def check_links(path: Path, root: Path) -> list[str]:
    """Return the broken links of the Markdown file *path* (empty when all resolve)."""
    text = _FENCE_RE.sub("", path.read_text(encoding="utf-8"))
    errors: list[str] = []
    root = root.resolve()
    for match in _LINK_RE.finditer(text):
        target = match.group(2) or match.group(3) or ""
        if target.startswith("mailto:"):
            errors.append(f"{path.as_posix()}: mail link not allowed: {target}")
            continue
        if "://" in target:
            parsed = urlparse(target)
            if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
                errors.append(f"{path.as_posix()}: link to a host outside the allowlist: {target}")
            continue
        file_part, _, anchor = target.partition("#")
        resolved = (path.parent / file_part).resolve() if file_part else path.resolve()
        if not resolved.is_relative_to(root) or not resolved.exists():
            errors.append(f"{path.as_posix()}: broken link: {target}")
            continue
        if anchor and resolved.suffix == ".md" and anchor not in anchors(resolved):
            errors.append(f"{path.as_posix()}: missing anchor: {target}")
    return errors
