"""Shared view components (P27-T02).

Components for the four states (empty, loading, error, blocked), the
SYNTHETIC banner, the label and data_origin stamp, the exact-proposal-hash
confirmation, and the advisory footer.

Spec: Part 3 §3.17, §3.9; Part 4 §4.13; P27-T02.
"""

from __future__ import annotations

import html
import secrets as _secrets

from views.catalogue import ADVISORY_FOOTER, ROLE_DISPLAY_NAMES, STATE_CODES, t

__all__ = [
    "escape",
    "state_component",
    "synthetic_banner",
    "label_stamp",
    "data_origin_stamp",
    "advisory_footer",
    "confirmation_component",
    "role_display",
    "generate_nonce",
    "csrf_token",
]


def escape(text: str) -> str:
    """HTML-escape *text* for safe rendering (autoescaping)."""
    return html.escape(str(text), quote=True)


def generate_nonce() -> str:
    """Generate a per-response CSP nonce."""
    return _secrets.token_hex(16)


def csrf_token() -> str:
    """Generate a CSRF token for state-changing forms."""
    return _secrets.token_hex(32)


def state_component(state: str, code: str | None = None) -> str:
    """Render a state component (empty, loading, error, blocked).

    Each state shows its stable code (Part 4 §4.13).
    """
    stable_code = code or STATE_CODES.get(state, state.upper())
    label = t(f"state.{state}") if state in STATE_CODES else state
    return (
        f'<div class="state state-{escape(state)}" '
        f'data-state-code="{escape(stable_code)}">'
        f'<span class="state-code">{escape(stable_code)}</span> '
        f'<span class="state-label">{escape(label)}</span>'
        "</div>"
    )


def synthetic_banner() -> str:
    """Render the persistent SYNTHETIC banner."""
    return (
        '<div class="synthetic-banner" role="alert" aria-live="polite">'
        f"{escape(t('synthetic.banner'))}"
        "</div>"
    )


def label_stamp(label: str) -> str:
    """Render a label stamp."""
    return f'<span class="label-stamp label-{escape(label.lower())}">{escape(label)}</span>'


def data_origin_stamp(origin: str) -> str:
    """Render the data_origin stamp."""
    return f'<span class="data-origin-stamp" data-origin="{escape(origin)}">{escape(origin)}</span>'


def advisory_footer() -> str:
    """Render the advisory footer."""
    return (
        '<footer class="advisory-footer" role="contentinfo">'
        f"<p>{escape(ADVISORY_FOOTER)}</p>"
        "</footer>"
    )


def confirmation_component(proposal_hash: str, action: str = "") -> str:
    """Render a confirmation showing the exact proposal hash."""
    return (
        '<div class="confirmation" role="alertdialog" aria-label="Confirm action">'
        f'<p class="confirmation-title">{escape(t("confirmation.title"))}</p>'
        f'<p class="confirmation-hash">{escape(t("confirmation.proposal_hash"))} '
        f"<code>{escape(proposal_hash)}</code></p>"
        f'<p class="confirmation-action">{escape(action)}</p>'
        "</div>"
    )


def role_display(role_id: str) -> str:
    """Render the role display name beside its role id."""
    display = ROLE_DISPLAY_NAMES.get(role_id, role_id)
    return (
        f'<span class="role-display" data-role-id="{escape(role_id)}">'
        f'<span class="role-name">{escape(display)}</span> '
        f'<span class="role-id">({escape(role_id)})</span>'
        "</span>"
    )
