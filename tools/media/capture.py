"""Scripted hero capture of the interactive API documentation (P31-T08).

``python -m tools.media.capture`` starts the demo stack on the loopback
interface, opens the project-owned interactive documentation page of the
running API in the browser test tool (Playwright, Chromium), executes one
SYNTHETIC case step by step from creation to its Passport, takes a screenshot
for every state, and assembles the frames with the project-owned encoder
(``tools/media/apng.py``) into ``docs/media/hero.png`` with the static poster
``docs/media/hero-poster.png``.  The frames are stored under
``docs/media/hero-frames/`` and their timing in ``docs/media/hero-timing.json``.

The page lists the operations of the live OpenAPI document and runs each step
as a real request against the running stack.  The interactive page of the API
framework is not used because its assets load from a host outside the egress
allowlist (Part 8 §8.2).  The API has no operation that issues a Passport for a
case created through it (the F06 route answers PENDING); the last step
therefore shows the Passport of the walking skeleton for the same seed,
verified offline with the standalone verifier, and the page labels it so.

Before any screenshot the page text is scanned for personal data and real host
names; a hit stops the capture.  Seed and timing are fixed in
``tools/media/seed.json``.

Spec: Part 4 §4.10; P31-T08.
"""

from __future__ import annotations

import base64
import hashlib
import json
import re
import socket
import sys
import threading
import time
from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

__all__ = [
    "SEED_FILE",
    "MEDIA_DIR",
    "load_seed",
    "build_app",
    "run_steps",
    "scan_content",
    "page_html",
    "capture",
    "main",
]

_ROOT = Path(__file__).resolve().parents[2]
SEED_FILE = Path("tools/media/seed.json")
MEDIA_DIR = Path("docs/media")
LABEL = "SYNTHETIC DATA"
_PRINCIPAL = ("SYN-OPERATOR-0042", "SYN-TEN-0001")

_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"\+\d[\d ()-]{7,}\d")
_HOST_RE = re.compile(r"\b(?:[a-z0-9-]+\.)+(?:com|net|org|io|dev|ae|de|uk|eu|gov|info|biz|app)\b")
_ALLOWED_TOKENS = {"127.0.0.1", "localhost"}


def load_seed(root: Path = _ROOT) -> dict[str, object]:
    """Return the fixed seed and timing of the capture."""
    data = json.loads((root / SEED_FILE).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("seed file must hold an object")
    return data


def build_app() -> FastAPI:
    """Return the capture application: the demo API with one SYNTHETIC operator."""
    from fastapi.responses import HTMLResponse, JSONResponse

    from api.app import AppPorts, create_app
    from api.authentication import operator_principal, tenant_principal
    from capabilities.k14.demo import create_demo
    from kernel.auth.roles import ROLE_OPERATOR, Principal
    from tools.docs.stack import _TextReader

    principal = Principal(principal_id=_PRINCIPAL[0], role=ROLE_OPERATOR, tenant_id=_PRINCIPAL[1])
    api: FastAPI = create_app(AppPorts(intake=create_demo(_TextReader())))
    api.dependency_overrides[tenant_principal] = lambda: principal
    api.dependency_overrides[operator_principal] = lambda: principal
    seed = load_seed()

    @api.get("/capture/passport", include_in_schema=False)
    def passport() -> JSONResponse:
        return JSONResponse(_passport(int(str(seed["seed"]))))

    @api.get("/capture/steps", include_in_schema=False)
    def steps() -> JSONResponse:
        return JSONResponse(_steps(seed))

    @api.get("/capture/documents", include_in_schema=False)
    def documents(case_id: str) -> JSONResponse:
        return JSONResponse(_documents_body(case_id))

    @api.get("/capture", include_in_schema=False)
    def page() -> HTMLResponse:
        return HTMLResponse(page_html())

    return api


def _passport(seed: int) -> dict[str, object]:
    from kernel.skeleton import run_skeleton
    from tools.verifier import verify_records

    result = run_skeleton(seed)
    ok, _broken = verify_records([r.to_dict() for r in result.records])
    return {
        "source": "walking skeleton of the kernel (not an API operation)",
        "case_label": "SYNTHETIC",
        "decision": result.decision,
        "records": len(result.records),
        "structural_ok": result.structural_ok,
        "bundle_ok": result.bundle_ok,
        "replay_ok": result.replay_ok,
        "standalone_verifier": "pass" if ok else "fail",
    }


def _documents_body(case_id: str) -> dict[str, object]:
    from capabilities.k14.demo import DOCUMENTS

    return {
        "facts": {
            "case_id": case_id,
            "documents": [
                {
                    "filename": doc.filename,
                    "document_type": doc.document_type,
                    "content_base64": base64.b64encode(doc.payload).decode(),
                    "parallel_group": doc.parallel_group,
                }
                for doc in DOCUMENTS
            ],
        }
    }


def _steps(seed: dict[str, object]) -> list[dict[str, object]]:
    case_key = str(seed["idempotency_key"])
    return [
        {"title": "Check the running stack", "method": "GET", "path": "/api/v1/health"},
        {
            "title": "Create a SYNTHETIC case",
            "method": "POST",
            "path": "/api/v1/cases",
            "body": {"idempotency_key": case_key, "label": "SYNTHETIC"},
        },
        {
            "title": "Read the case documents (K14 bilingual intake)",
            "method": "POST",
            "path": "/api/v1/capabilities/K14/invoke",
            "body": "documents",
        },
        {
            "title": "Check consistency across documents (F01)",
            "method": "GET",
            "path": "/api/v1/capabilities/F01/result?case_id={case_id}",
        },
        {
            "title": "Read the evidence records",
            "method": "GET",
            "path": "/api/v1/capabilities/K14/evidence?case_id={case_id}",
        },
        {
            "title": "Ask the API for the Shipment Passport (F06)",
            "method": "POST",
            "path": "/api/v1/capabilities/F06/invoke",
            "body": {"facts": {"case_id": "{case_id}"}},
        },
        {
            "title": "Passport of the SYNTHETIC case, verified offline",
            "method": "GET",
            "path": "/capture/passport",
        },
    ]


def _display_body(body: object) -> object:
    """Shorten document contents for display; every other field is shown as sent."""
    if isinstance(body, dict):
        return {
            k: (
                f"<{len(base64.b64decode(v))} bytes, SYNTHETIC>"
                if k == "content_base64"
                else _display_body(v)
            )
            for k, v in body.items()
        }
    if isinstance(body, list):
        return [_display_body(v) for v in body]
    return body


def run_steps(client: TestClient, seed: dict[str, object]) -> list[dict[str, object]]:
    """Run every capture step against *client* and return what the page shows."""
    shown: list[dict[str, object]] = []
    case_id = ""
    for step in _steps(seed):
        path = str(step["path"]).replace("{case_id}", case_id)
        body = step.get("body")
        if body == "documents":
            body = _documents_body(case_id)
        elif body is not None:
            body = json.loads(json.dumps(body).replace("{case_id}", case_id))
        get = step["method"] == "GET"
        response = client.get(path) if get else client.post(path, json=body)
        payload = response.json()
        if path == "/api/v1/cases" and isinstance(payload, dict):
            case_id = str(payload.get("case_id", ""))
        shown.append(
            {
                "title": step["title"],
                "request": f"{step['method']} {path}",
                "body": _display_body(body),
                "status": response.status_code,
                "response": payload,
            }
        )
    return shown


def scan_content(text: str) -> list[str]:
    """Return personal data and real host names found in *text*."""
    hits = [f"e-mail address: {m}" for m in _EMAIL_RE.findall(text)]
    hits += [f"phone number: {m}" for m in _PHONE_RE.findall(text)]
    hits += [f"host name: {m}" for m in _HOST_RE.findall(text.lower()) if m not in _ALLOWED_TOKENS]
    return hits


def page_html() -> str:
    """Return the interactive documentation page served by the capture stack."""
    template = (Path(__file__).resolve().parent / "page.html").read_text(encoding="utf-8")
    return template.replace("{LABEL}", LABEL)


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def capture(root: Path = _ROOT) -> dict[str, object]:
    """Run the scripted capture and write the frames, timing, animation and poster."""
    import uvicorn
    from playwright.sync_api import sync_playwright

    from tools.docs.guide import browser_executable
    from tools.media.apng import encode_apng

    seed = load_seed(root)
    app = build_app()

    port = _free_port()
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    while not server.started:
        time.sleep(0.05)
    width, height = (int(v) for v in seed["viewport"])  # type: ignore[attr-defined]
    hold = seed["hold_ms"]
    frames: list[tuple[str, bytes, int]] = []
    try:
        with sync_playwright() as tool:
            browser = tool.chromium.launch(executable_path=browser_executable())
            page = browser.new_page(
                viewport={"width": width, "height": height}, device_scale_factor=1
            )
            page.goto(f"http://127.0.0.1:{port}/capture")
            page.wait_for_selector("body[data-ready='1']")

            def shot(name: str, delay: int) -> None:
                hits = scan_content(page.inner_text("body"))
                if hits:
                    raise RuntimeError(f"capture stopped, page content: {hits}")
                frames.append((name, page.screenshot(type="png"), delay))

            shot("00-operations", int(hold["intro"]))  # type: ignore[index]
            for i in range(len(_steps(seed))):
                page.evaluate(f"show({i})")
                shot(f"{i + 1:02d}a-request", int(hold["request"]))  # type: ignore[index]
                page.click("#execute")
                page.wait_for_selector(f"body[data-done='{i}']")
                shot(f"{i + 1:02d}b-response", int(hold["response"]))  # type: ignore[index]
            browser.close()
    finally:
        server.should_exit = True
        thread.join(timeout=10)
    media = root / MEDIA_DIR
    frame_dir = media / "hero-frames"
    frame_dir.mkdir(parents=True, exist_ok=True)
    for old in frame_dir.glob("*.png"):
        old.unlink()
    timing: list[dict[str, object]] = []
    for name, data, delay in frames:
        (frame_dir / f"{name}.png").write_bytes(data)
        timing.append(
            {
                "frame": f"hero-frames/{name}.png",
                "delay_ms": delay,
                "sha256": hashlib.sha256(data).hexdigest(),
            }
        )
    animation = encode_apng([f[1] for f in frames], [f[2] for f in frames], plays=0)
    (media / "hero.png").write_bytes(animation)
    (media / "hero-poster.png").write_bytes(frames[-1][1])
    summary: dict[str, object] = {
        "seed": seed["seed"],
        "label": LABEL,
        "viewport": [width, height],
        "frames": timing,
        "duration_ms": sum(f[2] for f in frames),
        "animation": "hero.png",
        "poster": "hero-poster.png",
        "alt": (
            "Animated capture of a synthetic case moving from creation to its Passport in the "
            "interactive API documentation."
        ),
    }
    (media / "hero-timing.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main(argv: Sequence[str] | None = None) -> int:
    """Run the capture."""
    _ = list(sys.argv[1:] if argv is None else argv)
    summary = capture()
    print(f"frames: {len(summary['frames'])}, duration: {summary['duration_ms']} ms")  # type: ignore[arg-type]
    return 0


if __name__ == "__main__":
    sys.exit(main())
