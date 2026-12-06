"""Usage guide renderer: Markdown source to HTML and the printed PDF (P31-T04).

``python -m tools.docs.guide`` regenerates ``docs/guide/usage-guide.html`` from
``docs/guide/usage-guide.md`` (standard library only, deterministic).
``python -m tools.docs.guide --pdf`` also prints that HTML to
``docs/guide/usage-guide.pdf`` with the browser test tool (Playwright, Chromium,
tagged output) and writes ``docs/guide/usage-guide.pdf.json``, which records
the hash of the HTML the PDF was printed from.

Spec: Part 7 §7.6; P31-T04.
"""

from __future__ import annotations

import hashlib
import html
import json
import os
import re
import sys
from collections.abc import Sequence
from pathlib import Path

__all__ = [
    "GUIDE_MD",
    "GUIDE_HTML",
    "GUIDE_PDF",
    "GUIDE_MANIFEST",
    "render_html",
    "slug",
    "browser_executable",
    "write_pdf",
    "main",
]

_ROOT = Path(__file__).resolve().parents[2]
GUIDE_MD = Path("docs/guide/usage-guide.md")
GUIDE_HTML = Path("docs/guide/usage-guide.html")
GUIDE_PDF = Path("docs/guide/usage-guide.pdf")
GUIDE_MANIFEST = Path("docs/guide/usage-guide.pdf.json")

_STYLE = (
    "body{font-family:Helvetica,Arial,sans-serif;font-size:11pt;line-height:1.45;"
    "color:#1b1f24;max-width:46em;margin:2em auto;padding:0 1em}"
    "h1,h2,h3,h4{color:#0b3d5c}h2{border-bottom:1px solid #9fb6c6;padding-bottom:.2em}"
    "table{border-collapse:collapse;margin:.6em 0}th,td{border:1px solid #9fb6c6;"
    "padding:.25em .5em;text-align:left;vertical-align:top}"
    "pre{background:#eef3f6;border-left:3px solid #0b3d5c;padding:.6em;white-space:pre-wrap}"
    "code{font-family:Menlo,Consolas,monospace;font-size:.92em}"
    ".banner{border:2px solid #0b3d5c;padding:.3em .6em;display:inline-block;font-weight:bold}"
)

_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_CODE_RE = re.compile(r"`([^`]+)`")


def slug(text: str) -> str:
    """Return the anchor of a heading (lower case, punctuation removed, spaces as hyphens)."""
    cleaned = re.sub(r"[^a-z0-9 -]", "", text.lower())
    return re.sub(r" ", "-", cleaned.strip())


def _inline(text: str) -> str:
    parts: list[str] = []
    last = 0
    for match in _CODE_RE.finditer(text):
        parts.append(_links(text[last : match.start()]))
        parts.append(f"<code>{html.escape(match.group(1))}</code>")
        last = match.end()
    parts.append(_links(text[last:]))
    return "".join(parts)


def _links(text: str) -> str:
    out: list[str] = []
    last = 0
    for match in _LINK_RE.finditer(text):
        out.append(html.escape(text[last : match.start()]))
        target = match.group(2)
        out.append(f'<a href="{html.escape(target)}">{html.escape(match.group(1))}</a>')
        last = match.end()
    out.append(html.escape(text[last:]))
    return "".join(out)


def _table(rows: list[str]) -> list[str]:
    cells = [[c.strip() for c in row.strip().strip("|").split("|")] for row in rows]
    head, body = cells[0], cells[2:]
    out = [
        "<table>",
        "<thead><tr>" + "".join(f"<th>{_inline(c)}</th>" for c in head) + "</tr></thead>",
    ]
    out.append("<tbody>")
    out.extend("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in row) + "</tr>" for row in body)
    out.append("</tbody></table>")
    return out


def render_html(markdown: str) -> str:
    """Render the Markdown subset used by the guide to a complete HTML document."""
    lines = markdown.splitlines()
    body: list[str] = []
    title = "Usage guide"
    index = 0
    while index < len(lines):
        line = lines[index]
        if line.startswith("```"):
            end = index + 1
            while end < len(lines) and lines[end].strip() != "```":
                end += 1
            code = "\n".join(lines[index + 1 : end])
            body.append(f"<pre><code>{html.escape(code)}</code></pre>")
            index = end + 1
            continue
        heading = re.match(r"^(#{1,4}) (.+)$", line)
        if heading:
            level = len(heading.group(1))
            text = heading.group(2)
            if level == 1:
                title = text
            body.append(f'<h{level} id="{slug(text)}">{_inline(text)}</h{level}>')
            index += 1
            continue
        if line.startswith("|"):
            end = index
            while end < len(lines) and lines[end].startswith("|"):
                end += 1
            body.extend(_table(lines[index:end]))
            index = end
            continue
        if re.match(r"^(\d+\.|-) ", line):
            ordered = line[0].isdigit()
            tag = "ol" if ordered else "ul"
            items: list[str] = []
            while index < len(lines) and re.match(r"^(\d+\.|-) ", lines[index]):
                items.append(re.sub(r"^(\d+\.|-) ", "", lines[index]))
                index += 1
            body.append(f"<{tag}>" + "".join(f"<li>{_inline(i)}</li>" for i in items) + f"</{tag}>")
            continue
        if not line.strip():
            index += 1
            continue
        paragraph: list[str] = []
        while (
            index < len(lines)
            and lines[index].strip()
            and not re.match(r"^(#{1,4} |```|\||\d+\. |- )", lines[index])
        ):
            paragraph.append(lines[index])
            index += 1
        body.append(f"<p>{_inline(' '.join(paragraph))}</p>")
    head = (
        '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        f"<title>{html.escape(title)}</title>\n<style>{_STYLE}</style>\n</head>\n<body>\n"
        '<p class="banner">SYNTHETIC DATA</p>\n'
    )
    return head + "\n".join(body) + "\n</body>\n</html>\n"


def browser_executable() -> str | None:
    """Return the Chromium executable for the browser test tool.

    ``CTC_BROWSER_EXECUTABLE`` names it explicitly.  Otherwise the newest
    headless shell installed by the tool's own install command is used; when
    none is found the tool's default resolution applies (``None``).
    """
    explicit = os.environ.get("CTC_BROWSER_EXECUTABLE")
    if explicit:
        return explicit
    cache = (
        Path(os.environ.get("PLAYWRIGHT_BROWSERS_PATH", ""))
        if os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
        else Path.home()
        / ("Library/Caches/ms-playwright" if sys.platform == "darwin" else ".cache/ms-playwright")
    )
    candidates = sorted(cache.glob("chromium_headless_shell-*/*/chrome-headless-shell"))
    candidates += sorted(cache.glob("chromium_headless_shell-*/*/headless_shell"))
    return str(candidates[-1]) if candidates else None


def _normalized(pdf: bytes, base: str) -> bytes:
    """Drop the creation and modification timestamps so equal input gives equal bytes.

    The project states no exact dates (Part 1 §11.2); the browser writes the
    print time into the document information, which is removed here.  Link
    targets are written relative to the guide (*base* is the absolute prefix
    the browser used), so no local path of the build machine is stored.  The
    document structure (tags, outline) is kept unchanged.
    """
    import io
    from urllib.parse import unquote, urlparse

    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import DictionaryObject, NameObject, TextStringObject

    mapping: dict[bytes, bytes] = {}

    def renumber(match: re.Match[bytes]) -> bytes:
        key = match.group(0)
        if key not in mapping:
            width = len(match.group(1))
            mapping[key] = b"node" + str(len(mapping) + 1).zfill(width).encode()
        return mapping[key]

    # Structure element ids follow the browser's internal node counter, which
    # varies between runs; renumber them by first appearance (same width, so
    # every byte offset is kept).
    pdf = re.sub(rb"node(\d{8})", renumber, pdf)
    writer = PdfWriter(clone_from=PdfReader(io.BytesIO(pdf)))
    info = writer._info.get_object() if writer._info is not None else None
    if isinstance(info, DictionaryObject):
        for key in ("/CreationDate", "/ModDate"):
            info.pop(NameObject(key), None)
    for page in writer.pages:
        for annotation in page.get("/Annots") or []:
            action = annotation.get_object().get("/A")
            if isinstance(action, DictionaryObject) and "/URI" in action:
                uri = str(action["/URI"])
                if uri.startswith("file://"):
                    target, _, anchor = unquote(urlparse(uri).path).partition("#")
                    relative = os.path.relpath(target, base)
                    fragment = urlparse(uri).fragment
                    relative += f"#{fragment}" if fragment else anchor
                    action[NameObject("/URI")] = TextStringObject(relative)
    writer._ID = None
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def write_pdf(root: Path) -> dict[str, object]:
    """Print the guide HTML to PDF with tagged output and write the manifest."""
    from playwright.sync_api import sync_playwright

    html_path = (root / GUIDE_HTML).resolve()
    with sync_playwright() as tool:
        browser = tool.chromium.launch(executable_path=browser_executable())
        page = browser.new_page()
        page.goto(html_path.as_uri())
        pdf = page.pdf(format="A4", tagged=True, outline=True, print_background=True)
        version = browser.version
        browser.close()
    printed = _normalized(pdf, str(html_path.parent))
    (root / GUIDE_PDF).write_bytes(printed)
    manifest: dict[str, object] = {
        "source": GUIDE_HTML.as_posix(),
        "source_sha256": hashlib.sha256(html_path.read_bytes()).hexdigest(),
        "pdf": GUIDE_PDF.as_posix(),
        "pdf_sha256": hashlib.sha256(printed).hexdigest(),
        "tagged": True,
        "browser": f"Chromium {version}",
        "tool": "playwright",
    }
    (root / GUIDE_MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main(argv: Sequence[str] | None = None) -> int:
    """Regenerate the HTML (and with ``--pdf`` the printed form)."""
    args = list(sys.argv[1:] if argv is None else argv)
    root = _ROOT
    source = (root / GUIDE_MD).read_text(encoding="utf-8")
    (root / GUIDE_HTML).write_text(render_html(source), encoding="utf-8")
    if "--pdf" in args:
        write_pdf(root)
    return 0


if __name__ == "__main__":
    sys.exit(main())
