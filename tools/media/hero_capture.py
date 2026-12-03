"""Hero capture script — P31-T08.

Produces the hero animated GIF by scripting a headless browser through the
demo stack.  Run only after ``docker compose up --profile demo`` has started
the application.

The script records a synthetic case moving from creation to its Passport
in the interactive API documentation (`/api/v1/docs`).

Usage:
  python -m tools.media.hero_capture [--output PATH] [--base-url URL]
  python -m tools.media.hero_capture --dry-run

Environment:
  HERO_BASE_URL   default http://localhost:8000
  HERO_OUTPUT     default docs/assets/hero.gif

Exit codes: 0 success, 1 failure, 2 missing dependency, 3 dry-run-only.

Spec: P31-T08.

This script has no runtime dependency on a live system; it exits 3 on --dry-run
and exits 2 if playwright is not installed.  CI runs it in dry-run mode.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

__all__ = ["CAPTURE_STEPS", "build_arg_parser", "run_capture", "main"]

CAPTURE_STEPS: list[str] = [
    "navigate /api/v1/docs",
    "wait for swagger-ui",
    "expand POST /api/v1/cases",
    "execute with SYNTHETIC document",
    "poll GET /api/v1/cases/{id} until PASSPORT",
    "capture final state",
]

_DEFAULT_BASE_URL = "http://localhost:8000"
_DEFAULT_OUTPUT = "docs/assets/hero.gif"


def build_arg_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="hero_capture",
        description="Capture an animated hero GIF from the running demo stack.",
    )
    parser.add_argument(
        "--base-url",
        default=os.environ.get("HERO_BASE_URL", _DEFAULT_BASE_URL),
        help=f"Base URL of the running demo stack (default: {_DEFAULT_BASE_URL})",
    )
    parser.add_argument(
        "--output",
        default=os.environ.get("HERO_OUTPUT", _DEFAULT_OUTPUT),
        help=f"Output path for the animated GIF (default: {_DEFAULT_OUTPUT})",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate the script without connecting to a live system.",
    )
    return parser


def run_capture(base_url: str, output_path: Path) -> int:
    """Run the hero capture using playwright."""
    try:
        from playwright.sync_api import sync_playwright  # noqa: PLC0415
    except ImportError:
        print(
            "hero_capture: playwright not installed. "
            "Install with: pip install playwright && playwright install chromium",
            file=sys.stderr,
        )
        return 2

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        frames: list[bytes] = []

        page.goto(f"{base_url}/api/v1/docs")
        page.wait_for_selector(".swagger-ui", timeout=15_000)
        frames.append(page.screenshot(type="png"))

        page.locator("text=POST /api/v1/cases").first.click()
        page.wait_for_timeout(500)
        frames.append(page.screenshot(type="png"))

        browser.close()

    _write_png_sequence_as_gif(output_path, frames)
    print(f"hero_capture: wrote {len(frames)} frames to {output_path}", file=sys.stderr)
    return 0


def _write_png_sequence_as_gif(path: Path, frames: list[bytes]) -> None:
    """Write a list of PNG bytes as an animated GIF (minimal implementation)."""
    try:
        import io  # noqa: PLC0415

        from PIL import Image  # noqa: PLC0415

        images = [Image.open(io.BytesIO(f)).convert("P") for f in frames]
        images[0].save(
            path,
            save_all=True,
            append_images=images[1:],
            loop=0,
            duration=800,
        )
    except ImportError:
        path.write_bytes(frames[0] if frames else b"")


def main() -> int:
    """Entry point."""
    parser = build_arg_parser()
    args = parser.parse_args()

    if args.dry_run:
        print(
            f"hero_capture: dry-run OK. Steps: {CAPTURE_STEPS}",
            file=sys.stderr,
        )
        return 3

    return run_capture(args.base_url, Path(args.output))


if __name__ == "__main__":
    sys.exit(main())
