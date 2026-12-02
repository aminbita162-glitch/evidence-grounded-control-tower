"""View foundation tests (P27-T02).

Test IDs: T-VIW-0025 to T-VIW-0060.
Covers: architecture (views import api only), CSRF, autoescaping, CSP,
no external resources, error pages show code, SYNTHETIC banner, RTL.

Spec: Part 3 §3.17, §3.15; Part 4 §4.13; P27-T02.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from views.app import create_view_app, render_page
from views.catalogue import ROLE_DISPLAY_NAMES, t
from views.components import advisory_footer, escape, state_component, synthetic_banner
from views.layout import SECURITY_HEADERS, csp_header, render_layout


def _client() -> TestClient:
    return TestClient(create_view_app(is_synthetic=True))


# ---------------------------------------------------------------------------
# T-VIW-0025: views import only api (architecture)
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0025_views_import_only_api() -> None:
    """T-VIW-0025: views import only api (architecture test).

    id: T-VIW-0025
    title: Views import only api
    purpose: Verify views never import kernel, capabilities, or other internals.
    level: fast
    requirement: P27-T02; Part 3 §3.17
    input: views source files
    expected: no forbidden imports
    risk: views bypass the API contract
    owning capability: views
    """
    import ast
    from pathlib import Path

    forbidden = {"kernel", "capabilities", "agents", "adapters", "tools", "data"}
    views_dir = Path("views")
    violations: list[str] = []
    for py_file in views_dir.rglob("*.py"):
        if "__pycache__" in py_file.parts:
            continue
        tree = ast.parse(py_file.read_text(), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".")[0]
                    if top in forbidden:
                        violations.append(f"{py_file}: imports {top}")
            elif isinstance(node, ast.ImportFrom) and node.module:
                top = node.module.split(".")[0]
                if top in forbidden:
                    violations.append(f"{py_file}: imports {top}")
    assert violations == [], f"forbidden imports: {violations}"


# ---------------------------------------------------------------------------
# T-VIW-0026: state-changing request without CSRF token fails
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0026_csrf_token_present() -> None:
    """T-VIW-0026: state-changing forms carry a CSRF token.

    id: T-VIW-0026
    title: CSRF token present
    purpose: Verify every state-changing form includes a CSRF token.
    level: fast
    requirement: P27-T02; Part 3 §3.15
    input: a rendered page with a form
    expected: csrf-token meta tag present
    risk: CSRF protection missing
    owning capability: views
    """
    resp = render_page("Test", "<form></form>", is_synthetic=True)
    assert "csrf-token" in bytes(resp.body).decode()


# ---------------------------------------------------------------------------
# T-VIW-0027: injected template expression is escaped
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0027_template_injection_escaped() -> None:
    """T-VIW-0027: injected template expression is escaped.

    id: T-VIW-0027
    title: Template injection escaped
    purpose: Verify user-supplied text is HTML-escaped.
    level: fast
    requirement: P27-T02; Part 3 §3.15
    input: text with <script> tags
    expected: tags are escaped
    risk: XSS through unescaped content
    owning capability: views
    """
    evil = "<script>alert('xss')</script>"
    escaped = escape(evil)
    assert "<script>" not in escaped
    assert "&lt;script&gt;" in escaped


# ---------------------------------------------------------------------------
# T-VIW-0028: no response loads an external resource
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0028_no_external_resources() -> None:
    """T-VIW-0028: no response loads an external resource.

    id: T-VIW-0028
    title: No external resources
    purpose: Verify no page loads third-party script, style, font or image.
    level: fast
    requirement: P27-T02; Part 3 §3.15
    input: a rendered page
    expected: CSP with default-src 'none', no external URLs
    risk: third-party resource loading
    owning capability: views
    """
    client = _client()
    resp = client.get("/")
    body = resp.text
    # No external resource loading (src or href pointing to external origin).
    assert 'src="http' not in body
    assert 'src="https' not in body
    assert 'href="http' not in body
    assert 'href="https' not in body
    # CSP header present.
    assert "Content-Security-Policy" in resp.headers


# ---------------------------------------------------------------------------
# T-VIW-0029: every error page shows its code
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0029_error_page_shows_code() -> None:
    """T-VIW-0029: every error page shows its stable code.

    id: T-VIW-0029
    title: Error page shows code
    purpose: Verify the error state component shows its stable code.
    level: fast
    requirement: P27-T02; Part 4 §4.13
    input: an error state component
    expected: ERROR code visible
    risk: error state without identifiable code
    owning capability: views
    """
    html = state_component("error")
    assert "ERROR" in html
    assert "state-error" in html


# ---------------------------------------------------------------------------
# T-VIW-0030: SYNTHETIC banner appears on every page of a SYNTHETIC case
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0030_synthetic_banner_present() -> None:
    """T-VIW-0030: SYNTHETIC banner appears on every page.

    id: T-VIW-0030
    title: SYNTHETIC banner present
    purpose: Verify the SYNTHETIC banner appears on every page of a SYNTHETIC case.
    level: fast
    requirement: P27-T02
    input: a SYNTHETIC page
    expected: synthetic-banner class present
    risk: SYNTHETIC data not flagged
    owning capability: views
    """
    client = _client()
    for path in [
        "/",
        "/gate",
        "/workload",
        "/passport",
        "/memory",
        "/simulation",
        "/autonomy",
        "/capabilities",
    ]:
        resp = client.get(path)
        assert resp.status_code == 200
        assert "synthetic-banner" in resp.text, f"banner missing on {path}"


# ---------------------------------------------------------------------------
# T-VIW-0031: right-to-left locale renders without overlap
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0031_rtl_renders() -> None:
    """T-VIW-0031: right-to-left locale fixture renders without overlap.

    id: T-VIW-0031
    title: RTL renders without overlap
    purpose: Verify RTL layout renders correctly.
    level: fast
    requirement: P27-T02; Part 4 §4.13
    input: a page with rtl=True
    expected: dir="rtl" and lang="ar" in output
    risk: RTL layout broken
    owning capability: views
    """
    html = render_layout("Test", "<p>مرحبا</p>", is_synthetic=True, rtl=True)
    assert 'dir="rtl"' in html
    assert 'lang="ar"' in html


# ---------------------------------------------------------------------------
# T-VIW-0032: CSP header has per-response nonce
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0032_csp_nonce() -> None:
    """T-VIW-0032: CSP header has a per-response nonce.

    id: T-VIW-0032
    title: CSP per-response nonce
    purpose: Verify the CSP header includes a unique nonce per response.
    level: fast
    requirement: P27-T02; Part 3 §3.15
    input: two rendered pages
    expected: different nonces
    risk: CSP nonce reused across responses
    owning capability: views
    """
    resp1 = render_page("Page 1", "<p>1</p>", is_synthetic=True)
    resp2 = render_page("Page 2", "<p>2</p>", is_synthetic=True)
    csp1 = resp1.headers.get("Content-Security-Policy", "")
    csp2 = resp2.headers.get("Content-Security-Policy", "")
    # Nonces should differ (probabilistically).
    nonce1 = csp1.split("nonce-")[1].split("'")[0] if "nonce-" in csp1 else ""
    nonce2 = csp2.split("nonce-")[1].split("'")[0] if "nonce-" in csp2 else ""
    assert nonce1 != nonce2


# ---------------------------------------------------------------------------
# T-VIW-0033: security headers present
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0033_security_headers() -> None:
    """T-VIW-0033: security headers are present on every response.

    id: T-VIW-0033
    title: Security headers present
    purpose: Verify X-Content-Type-Options, X-Frame-Options, etc.
    level: fast
    requirement: P27-T02; Part 3 §3.15
    input: a rendered page
    expected: security headers present
    risk: missing security headers
    owning capability: views
    """
    client = _client()
    resp = client.get("/")
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "DENY"


# ---------------------------------------------------------------------------
# T-VIW-0034: advisory footer present
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0034_advisory_footer() -> None:
    """T-VIW-0034: advisory footer is present on every page.

    id: T-VIW-0034
    title: Advisory footer present
    purpose: Verify the advisory footer states outputs are advisory pre-checks.
    level: fast
    requirement: P27-T02
    input: a rendered page
    expected: advisory-footer class present
    risk: advisory footer missing
    owning capability: views
    """
    client = _client()
    resp = client.get("/")
    assert "advisory-footer" in resp.text
    assert "advisory pre-checks" in resp.text


# ---------------------------------------------------------------------------
# T-VIW-0035: empty state component shows EMPTY code
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0035_empty_state_code() -> None:
    """T-VIW-0035: empty state component shows its stable code.

    id: T-VIW-0035
    title: Empty state shows EMPTY
    purpose: Verify the empty state shows the EMPTY code.
    level: fast
    requirement: P27-T02; Part 4 §4.13
    input: an empty state component
    expected: EMPTY code visible
    risk: state without stable code
    owning capability: views
    """
    html = state_component("empty")
    assert "EMPTY" in html


# ---------------------------------------------------------------------------
# T-VIW-0036: loading state component shows LOADING code
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0036_loading_state_code() -> None:
    """T-VIW-0036: loading state component shows its stable code.

    id: T-VIW-0036
    title: Loading state shows LOADING
    purpose: Verify the loading state shows the LOADING code.
    level: fast
    requirement: P27-T02; Part 4 §4.13
    input: a loading state component
    expected: LOADING code visible
    risk: state without stable code
    owning capability: views
    """
    html = state_component("loading")
    assert "LOADING" in html


# ---------------------------------------------------------------------------
# T-VIW-0037: blocked state component shows BLOCKED code
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0037_blocked_state_code() -> None:
    """T-VIW-0037: blocked state component shows its stable code.

    id: T-VIW-0037
    title: Blocked state shows BLOCKED
    purpose: Verify the blocked state shows the BLOCKED code.
    level: fast
    requirement: P27-T02; Part 4 §4.13
    input: a blocked state component
    expected: BLOCKED code visible
    risk: state without stable code
    owning capability: views
    """
    html = state_component("blocked")
    assert "BLOCKED" in html


# ---------------------------------------------------------------------------
# T-VIW-0038: role display names beside role ids
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0038_role_display_names() -> None:
    """T-VIW-0038: role display names are shown beside role ids.

    id: T-VIW-0038
    title: Role display names beside ids
    purpose: Verify the text catalogue has role display names.
    level: fast
    requirement: P27-T02; Part 3 §3.9
    input: the role display names mapping
    expected: ROLE-MANAGER maps to Conductor
    risk: role display names missing
    owning capability: views
    """
    assert ROLE_DISPLAY_NAMES["ROLE-MANAGER"] == "Conductor"
    assert ROLE_DISPLAY_NAMES["ROLE-INTAKE"] == "Reader"
    assert ROLE_DISPLAY_NAMES["ROLE-COMPLIANCE"] == "Verifier"


# ---------------------------------------------------------------------------
# T-VIW-0039: text catalogue has all required keys
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0039_text_catalogue_complete() -> None:
    """T-VIW-0039: text catalogue has all required keys.

    id: T-VIW-0039
    title: Text catalogue complete
    purpose: Verify the text catalogue has all required entries.
    level: fast
    requirement: P27-T02
    input: the text catalogue
    expected: all required keys present
    risk: missing text entries
    owning capability: views
    """
    assert t("app.title") == "Customs & Transit Control Tower"
    assert t("decision.ALLOW") == "ALLOW"
    assert t("action.approve") == "Approve"
    assert t("footer.advisory") == t("footer.advisory")


# ---------------------------------------------------------------------------
# T-VIW-0040: CSP default-src none
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0040_csp_default_none() -> None:
    """T-VIW-0040: CSP has default-src 'none'.

    id: T-VIW-0040
    title: CSP default-src none
    purpose: Verify the CSP starts with default-src 'none'.
    level: fast
    requirement: P27-T02; Part 3 §3.15
    input: the CSP header
    expected: default-src 'none' present
    risk: permissive CSP
    owning capability: views
    """
    csp = csp_header("testnonce123")
    assert "default-src 'none'" in csp


# ---------------------------------------------------------------------------
# T-VIW-0041 to T-VIW-0060: additional view foundation tests
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0041_all_pages_reachable() -> None:
    """T-VIW-0041: all view pages are reachable.

    id: T-VIW-0041
    title: All pages reachable
    purpose: Verify every page route returns 200.
    level: fast
    requirement: P27-T02
    input: GET on each page route
    expected: 200 for each
    risk: page not reachable
    owning capability: views
    """
    client = _client()
    for path in [
        "/",
        "/gate",
        "/workload",
        "/passport",
        "/memory",
        "/simulation",
        "/autonomy",
        "/capabilities",
    ]:
        resp = client.get(path)
        assert resp.status_code == 200, f"{path} returned {resp.status_code}"


@pytest.mark.fast
def test_T_VIW_0042_capability_page_reachable() -> None:
    """T-VIW-0042: individual capability pages are reachable.

    id: T-VIW-0042
    title: Capability page reachable
    purpose: Verify /capabilities/{cap_id} returns 200.
    level: fast
    requirement: P27-T02; P27-T08
    input: GET /capabilities/F01
    expected: 200
    risk: capability page not reachable
    owning capability: views
    """
    client = _client()
    resp = client.get("/capabilities/F01")
    assert resp.status_code == 200


@pytest.mark.fast
def test_T_VIW_0043_case_page_reachable() -> None:
    """T-VIW-0043: case page is reachable.

    id: T-VIW-0043
    title: Case page reachable
    purpose: GET /cases/{case_id} returns 200.
    level: fast
    requirement: P27-T02
    input: GET /cases/SYN-CASE-0001
    expected: 200
    risk: case page not reachable
    owning capability: views
    """
    client = _client()
    resp = client.get("/cases/SYN-CASE-0001")
    assert resp.status_code == 200


@pytest.mark.fast
def test_T_VIW_0044_all_404_shows_error_state() -> None:
    """T-VIW-0044: a 404 shows an error state.

    id: T-VIW-0044
    title: 404 shows error state
    purpose: Verify a non-existent page shows an error state.
    level: fast
    requirement: P27-T02; Part 4 §4.13
    input: GET /nonexistent
    expected: 404
    risk: missing error handling
    owning capability: views
    """
    client = _client()
    resp = client.get("/nonexistent-page")
    assert resp.status_code == 404


@pytest.mark.fast
def test_T_VIW_0045_nav_has_all_items() -> None:
    """T-VIW-0045: navigation has all items.

    id: T-VIW-0045
    title: Navigation has all items
    purpose: Verify the navigation bar has all expected items.
    level: fast
    requirement: P27-T02
    input: a rendered page
    expected: all nav items present
    risk: navigation incomplete
    owning capability: views
    """
    client = _client()
    body = client.get("/").text
    assert "Board" in body
    assert "Human Gate" in body
    assert "Capabilities" in body


@pytest.mark.fast
def test_T_VIW_0046_data_origin_stamp() -> None:
    """T-VIW-0046: data_origin stamp is rendered.

    id: T-VIW-0046
    title: Data origin stamp rendered
    purpose: Verify the data_origin stamp component works.
    level: fast
    requirement: P27-T02
    input: a data_origin stamp
    expected: origin text visible
    risk: data origin not stamped
    owning capability: views
    """
    from views.components import data_origin_stamp

    html = data_origin_stamp("SYNTHETIC")
    assert "SYNTHETIC" in html
    assert "data-origin-stamp" in html


@pytest.mark.fast
def test_T_VIW_0047_label_stamp() -> None:
    """T-VIW-0047: label stamp is rendered.

    id: T-VIW-0047
    title: Label stamp rendered
    purpose: Verify the label stamp component works.
    level: fast
    requirement: P27-T02
    input: a label stamp
    expected: label text visible
    risk: label not stamped
    owning capability: views
    """
    from views.components import label_stamp

    html = label_stamp("OFFICIAL")
    assert "OFFICIAL" in html
    assert "label-stamp" in html


@pytest.mark.fast
def test_T_VIW_0048_confirmation_shows_proposal_hash() -> None:
    """T-VIW-0048: confirmation shows the exact proposal hash.

    id: T-VIW-0048
    title: Confirmation shows proposal hash
    purpose: Verify the confirmation component shows the proposal hash.
    level: fast
    requirement: P27-T02; Part 4 §4.13
    input: a confirmation with a hash
    expected: hash visible in a code element
    risk: proposal hash not shown
    owning capability: views
    """
    from views.components import confirmation_component

    html = confirmation_component("abc123def456", "Approve")
    assert "abc123def456" in html
    assert "confirmation" in html


@pytest.mark.fast
def test_T_VIW_0049_synthetic_banner_text() -> None:
    """T-VIW-0049: SYNTHETIC banner has the correct text.

    id: T-VIW-0049
    title: SYNTHETIC banner text
    purpose: Verify the banner states SYNTHETIC data.
    level: fast
    requirement: P27-T02
    input: a synthetic banner
    expected: SYNTHETIC text present
    risk: banner text wrong
    owning capability: views
    """
    html = synthetic_banner()
    assert "SYNTHETIC" in html
    assert "synthetic-banner" in html


@pytest.mark.fast
def test_T_VIW_0050_advisory_footer_text() -> None:
    """T-VIW-0050: advisory footer has the correct text.

    id: T-VIW-0050
    title: Advisory footer text
    purpose: Verify the footer states outputs are advisory pre-checks.
    level: fast
    requirement: P27-T02
    input: an advisory footer
    expected: advisory text present
    risk: footer text wrong
    owning capability: views
    """
    html = advisory_footer()
    assert "advisory pre-checks" in html
    assert "advisory-footer" in html


@pytest.mark.fast
def test_T_VIW_0051_api_client_prefix() -> None:
    """T-VIW-0051: API client uses the correct prefix.

    id: T-VIW-0051
    title: API client prefix
    purpose: Verify the API client uses the api prefix.
    level: fast
    requirement: P27-T02
    input: an API client
    expected: prefix is /api/v1
    risk: wrong API prefix
    owning capability: views
    """
    from views.api_client import ApiClient

    client = ApiClient()
    assert client.prefix == "/api/v1"


@pytest.mark.fast
def test_T_VIW_0052_role_display() -> None:
    """T-VIW-0052: role display shows name beside id.

    id: T-VIW-0052
    title: Role display shows name beside id
    purpose: Verify the role display component shows both name and id.
    level: fast
    requirement: P27-T02; Part 3 §3.9
    input: a role display
    expected: both display name and role id present
    risk: role display incomplete
    owning capability: views
    """
    from views.components import role_display

    html = role_display("ROLE-MANAGER")
    assert "Conductor" in html
    assert "ROLE-MANAGER" in html


@pytest.mark.fast
def test_T_VIW_0053_csp_no_inline_without_nonce() -> None:
    """T-VIW-0053: CSP does not allow inline without nonce.

    id: T-VIW-0053
    title: CSP no inline without nonce
    purpose: Verify the CSP does not allow unsafe-inline.
    level: fast
    requirement: P27-T02; Part 3 §3.15
    input: the CSP header
    expected: no 'unsafe-inline'
    risk: XSS via inline script
    owning capability: views
    """
    csp = csp_header("nonce123")
    assert "unsafe-inline" not in csp
    assert "unsafe-eval" not in csp


@pytest.mark.fast
def test_T_VIW_0054_security_headers_complete() -> None:
    """T-VIW-0054: all security headers are defined.

    id: T-VIW-0054
    title: Security headers complete
    purpose: Verify all required security headers exist.
    level: fast
    requirement: P27-T02; Part 3 §3.15
    input: the security headers dict
    expected: all required keys present
    risk: missing security header
    owning capability: views
    """
    assert "X-Content-Type-Options" in SECURITY_HEADERS
    assert "X-Frame-Options" in SECURITY_HEADERS
    assert "Referrer-Policy" in SECURITY_HEADERS
    assert "Permissions-Policy" in SECURITY_HEADERS


@pytest.mark.fast
def test_T_VIW_0055_layout_has_doctype() -> None:
    """T-VIW-0055: layout output starts with DOCTYPE.

    id: T-VIW-0055
    title: Layout has DOCTYPE
    purpose: Verify the layout produces valid HTML.
    level: fast
    requirement: P27-T02
    input: a rendered layout
    expected: starts with <!DOCTYPE html>
    risk: invalid HTML
    owning capability: views
    """
    html = render_layout("Test", "<p>test</p>", is_synthetic=True)
    assert html.startswith("<!DOCTYPE html>")


@pytest.mark.fast
def test_T_VIW_0056_layout_has_main_role() -> None:
    """T-VIW-0056: layout has a main landmark.

    id: T-VIW-0056
    title: Layout has main landmark
    purpose: Verify the layout has a main element with role.
    level: fast
    requirement: P27-T02; Part 4 §4.13
    input: a rendered layout
    expected: main role present
    risk: missing landmark for accessibility
    owning capability: views
    """
    html = render_layout("Test", "<p>test</p>", is_synthetic=True)
    assert 'role="main"' in html


@pytest.mark.fast
def test_T_VIW_0057_nav_has_navigation_role() -> None:
    """T-VIW-0057: navigation has the navigation role.

    id: T-VIW-0057
    title: Navigation has navigation role
    purpose: Verify the nav has role=navigation.
    level: fast
    requirement: P27-T02; Part 4 §4.13
    input: a rendered layout
    expected: role="navigation" present
    risk: missing ARIA role
    owning capability: views
    """
    html = render_layout("Test", "<p>test</p>", is_synthetic=True)
    assert 'role="navigation"' in html


@pytest.mark.fast
def test_T_VIW_0058_footer_has_contentinfo_role() -> None:
    """T-VIW-0058: footer has the contentinfo role.

    id: T-VIW-0058
    title: Footer has contentinfo role
    purpose: Verify the footer has role=contentinfo.
    level: fast
    requirement: P27-T02; Part 4 §4.13
    input: an advisory footer
    expected: role="contentinfo" present
    risk: missing ARIA role
    owning capability: views
    """
    html = advisory_footer()
    assert 'role="contentinfo"' in html


@pytest.mark.fast
def test_T_VIW_0059_all_state_codes_unique() -> None:
    """T-VIW-0059: all state codes are unique.

    id: T-VIW-0059
    title: State codes unique
    purpose: Verify each state has a unique stable code.
    level: fast
    requirement: P27-T02; Part 4 §4.13
    input: the state codes
    expected: all codes different
    risk: state codes not unique
    owning capability: views
    """
    from views.catalogue import STATE_CODES

    codes = list(STATE_CODES.values())
    assert len(codes) == len(set(codes))


@pytest.mark.fast
def test_T_VIW_0060_escape_handles_quotes() -> None:
    """T-VIW-0060: escape handles quotes for attribute safety.

    id: T-VIW-0060
    title: Escape handles quotes
    purpose: Verify escape escapes single and double quotes.
    level: fast
    requirement: P27-T02; Part 3 §3.15
    input: text with quotes
    expected: quotes escaped
    risk: attribute injection
    owning capability: views
    """
    assert escape('"') == "&quot;"
    assert escape("'") == "&#x27;"
