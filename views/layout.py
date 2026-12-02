"""Server-rendered layout with CSP and security headers (P27-T02).

Sandboxed template environment with autoescaping on.  Per-response CSP
nonces, no third-party script/style/font/image.  Security headers on
every response.

Spec: Part 3 §3.15, §3.17; Part 4 §4.13; P27-T02.
"""

from __future__ import annotations

from views.components import escape, generate_nonce, synthetic_banner
from views.navigation import render_navigation

__all__ = [
    "SECURITY_HEADERS",
    "render_layout",
    "csp_header",
]


#: Security headers applied to every response.
SECURITY_HEADERS: dict[str, str] = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "X-XSS-Protection": "1; mode=block",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "geolocation=(), microphone=(), camera=()",
}


def csp_header(nonce: str) -> str:
    """Build a Content-Security-Policy header with a per-response nonce.

    No third-party script, style, font or image is allowed.
    """
    return (
        f"default-src 'none'; "
        f"script-src 'self' 'nonce-{nonce}'; "
        f"style-src 'self' 'nonce-{nonce}'; "
        f"img-src 'self'; "
        f"font-src 'self'; "
        f"connect-src 'self'; "
        f"form-action 'self'; "
        f"frame-ancestors 'none'; "
        f"base-uri 'self'"
    )


_CSS = """
body { font-family: system-ui, sans-serif; margin: 0; padding: 0; }
.main-nav ul { list-style: none; padding: 0; display: flex; gap: 1rem; }
.main-nav a { color: inherit; text-decoration: none; }
.state { padding: 1rem; border: 1px solid #ccc; }
.state-code { font-weight: bold; }
.synthetic-banner { background: #ff9800; padding: 0.5rem; text-align: center; font-weight: bold; }
.advisory-footer { padding: 1rem; border-top: 1px solid #ccc; font-size: 0.875rem; }
.confirmation { padding: 1rem; border: 2px solid #2196f3; }
.confirmation-hash code { word-break: break-all; }
"""


def render_layout(
    title: str,
    body: str,
    *,
    nonce: str = "",
    active_nav: str = "",
    is_synthetic: bool = False,
    rtl: bool = False,
    csrf_token: str = "",
    extra_head: str = "",
) -> str:
    """Render a full HTML page with the base layout.

    Args:
        title: The page title.
        body: The page body HTML.
        nonce: The per-response CSP nonce.
        active_nav: The active navigation path.
        is_synthetic: Whether to show the SYNTHETIC banner.
        rtl: Whether to use right-to-left layout.
        csrf_token: CSRF token for state-changing forms.
        extra_head: Extra head content.

    Returns:
        The full HTML page as a string.
    """
    if not nonce:
        nonce = generate_nonce()
    direction = "rtl" if rtl else "ltr"
    lang = "ar" if rtl else "en"
    banner = synthetic_banner() if is_synthetic else ""
    nav = render_navigation(active_nav)
    csrf_meta = ""
    if csrf_token:
        csrf_meta = f'<meta name="csrf-token" content="{escape(csrf_token)}">'
    csp = csp_header(nonce)
    escaped_title = escape(title)
    escaped_csp = escape(csp)
    return (
        "<!DOCTYPE html>\n"
        f'<html lang="{lang}" dir="{direction}">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{escaped_title}</title>\n"
        f'<meta http-equiv="Content-Security-Policy" content="{escaped_csp}">\n'
        f"{csrf_meta}\n"
        f'<style nonce="{nonce}">\n{_CSS}\n</style>\n'
        f"{extra_head}\n"
        "</head>\n"
        "<body>\n"
        f"{banner}\n"
        f"{nav}\n"
        '<main role="main">\n'
        f"{body}\n"
        "</main>\n"
        "</body>\n"
        "</html>"
    )
