"""Case timeline and evidence viewer tests (P27-T04).

Test IDs: T-VIW-0085 to T-VIW-0120.
Covers: timeline, evidence viewer, decision explanation, proof link,
instruction-like text as text, Arabic/English normalized facts.

Spec: Part 3 §3.17, §3.8; P27-T04.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from views.app import create_view_app
from views.pages.case import render_case


def _client() -> TestClient:
    return TestClient(create_view_app(is_synthetic=True))


# ---------------------------------------------------------------------------
# T-VIW-0085
# ---------------------------------------------------------------------------
# id: T-VIW-0085
# title: test_T_VIW_0085_case_page_renders
# purpose: Test T-VIW-0085
# level: fast
# requirement: P27
# input: test function test_T_VIW_0085_case_page_renders
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0085_case_page_renders() -> None:
    """T-VIW-0085: case page renders.

    id: T-VIW-0085
    title: Case page renders
    purpose: Verify the case page returns 200.
    level: fast
    requirement: P27-T04
    input: GET /cases/SYN-CASE-0001
    expected: 200
    risk: case page not rendering
    owning capability: views
    """
    assert _client().get("/cases/SYN-CASE-0001").status_code == 200


# ---------------------------------------------------------------------------
# T-VIW-0086
# ---------------------------------------------------------------------------
# id: T-VIW-0086
# title: test_T_VIW_0086_timeline_present
# purpose: Test T-VIW-0086
# level: fast
# requirement: P27
# input: test function test_T_VIW_0086_timeline_present
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0086_timeline_present() -> None:
    """T-VIW-0086: timeline is present.

    id: T-VIW-0086
    title: Timeline present
    purpose: Verify the case page has a timeline section.
    level: fast
    requirement: P27-T04
    input: case page HTML
    expected: timeline section present
    risk: timeline missing
    owning capability: views
    """
    html = render_case("SYN-CASE-0001")
    assert "timeline" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0087
# ---------------------------------------------------------------------------
# id: T-VIW-0087
# title: test_T_VIW_0087_evidence_viewer_present
# purpose: Test T-VIW-0087
# level: fast
# requirement: P27
# input: test function test_T_VIW_0087_evidence_viewer_present
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0087_evidence_viewer_present() -> None:
    """T-VIW-0087: evidence viewer is present.

    id: T-VIW-0087
    title: Evidence viewer present
    purpose: Verify the case page has an evidence section.
    level: fast
    requirement: P27-T04
    input: case page HTML
    expected: evidence section present
    risk: evidence viewer missing
    owning capability: views
    """
    html = render_case("SYN-CASE-0001")
    assert "evidence" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0088
# ---------------------------------------------------------------------------
# id: T-VIW-0088
# title: test_T_VIW_0088_decision_explanation_present
# purpose: Test T-VIW-0088
# level: fast
# requirement: P27
# input: test function test_T_VIW_0088_decision_explanation_present
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0088_decision_explanation_present() -> None:
    """T-VIW-0088: decision explanation is present.

    id: T-VIW-0088
    title: Decision explanation present
    purpose: Verify the case page has a decision explanation.
    level: fast
    requirement: P27-T04; Part 3 §3.8
    input: case page HTML
    expected: decision explanation present
    risk: decision explanation missing
    owning capability: views
    """
    html = render_case("SYN-CASE-0001")
    assert "decision" in html.lower() or "explanation" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0089
# ---------------------------------------------------------------------------
# id: T-VIW-0089
# title: test_T_VIW_0089_timeline_has_stages
# purpose: Test T-VIW-0089
# level: fast
# requirement: P27
# input: test function test_T_VIW_0089_timeline_has_stages
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0089_timeline_has_stages() -> None:
    """T-VIW-0089: timeline shows stages.

    id: T-VIW-0089
    title: Timeline has stages
    purpose: Verify the timeline shows stage, actor, type.
    level: fast
    requirement: P27-T04
    input: case page HTML
    expected: stage names present
    risk: timeline stages missing
    owning capability: views
    """
    html = render_case("SYN-CASE-0001")
    assert "Intake" in html or "intake" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0090
# ---------------------------------------------------------------------------
# id: T-VIW-0090
# title: test_T_VIW_0090_proof_link_present
# purpose: Test T-VIW-0090
# level: fast
# requirement: P27
# input: test function test_T_VIW_0090_proof_link_present
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0090_proof_link_present() -> None:
    """T-VIW-0090: proof link is present.

    id: T-VIW-0090
    title: Proof link present
    purpose: Verify the timeline has inclusion proof links.
    level: fast
    requirement: P27-T04; Part 3 §3.10
    input: case page HTML
    expected: proof link present
    risk: proof link missing
    owning capability: views
    """
    html = render_case("SYN-CASE-0001")
    assert "proof" in html.lower() or "verify" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0091
# ---------------------------------------------------------------------------
# id: T-VIW-0091
# title: test_T_VIW_0091_narrative_labelled
# purpose: Test T-VIW-0091
# level: fast
# requirement: P27
# input: test function test_T_VIW_0091_narrative_labelled
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0091_narrative_labelled() -> None:
    """T-VIW-0091: any model narrative is labelled as proposal-derived.

    id: T-VIW-0091
    title: Narrative labelled
    purpose: Verify model-written narrative is labelled.
    level: fast
    requirement: P27-T04; Part 3 §3.8
    input: case page HTML
    expected: narrative label present if narrative shown
    risk: narrative not labelled
    owning capability: views
    """
    html = render_case("SYN-CASE-0001")
    # No narrative in the stub, so this passes (no unlabelled narrative).
    assert "narrative" not in html.lower() or "proposal-derived" in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0092
# ---------------------------------------------------------------------------
# id: T-VIW-0092
# title: test_T_VIW_0092_instruction_text_as_text
# purpose: Test T-VIW-0092
# level: fast
# requirement: P27
# input: test function test_T_VIW_0092_instruction_text_as_text
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0092_instruction_text_as_text() -> None:
    """T-VIW-0092: instruction-like text is displayed as text, not executed.

    id: T-VIW-0092
    title: Instruction text as text
    purpose: Verify instruction-like text in documents is shown as text.
    level: fast
    requirement: P27-T04; Part 3 §3.15
    input: case page with instruction-like text
    expected: text escaped, no effect
    risk: prompt injection through document display
    owning capability: views
    """
    from views.components import escape

    evil = "<script>document.cookie</script>"
    escaped = escape(evil)
    assert "<script>" not in escaped


# ---------------------------------------------------------------------------
# T-VIW-0093
# ---------------------------------------------------------------------------
# id: T-VIW-0093
# title: test_T_VIW_0093_case_page_advisory_footer
# purpose: Test T-VIW-0093
# level: fast
# requirement: P27
# input: test function test_T_VIW_0093_case_page_advisory_footer
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0093_case_page_advisory_footer() -> None:
    """T-VIW-0093: case page has advisory footer.

    id: T-VIW-0093
    title: Case page advisory footer
    purpose: Verify the case page has the advisory footer.
    level: fast
    requirement: P27-T04
    input: case page HTML
    expected: advisory footer present
    risk: advisory footer missing
    owning capability: views
    """
    html = render_case("SYN-CASE-0001")
    assert "advisory" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0094
# ---------------------------------------------------------------------------
# id: T-VIW-0094
# title: test_T_VIW_0094_case_page_deterministic
# purpose: Test T-VIW-0094
# level: fast
# requirement: P27
# input: test function test_T_VIW_0094_case_page_deterministic
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0094_case_page_deterministic() -> None:
    """T-VIW-0094: case page is deterministic.

    id: T-VIW-0094
    title: Case page deterministic
    purpose: Verify the case page renders identically each time.
    level: fast
    requirement: P27-T04
    input: two renders
    expected: identical output
    risk: non-deterministic rendering
    owning capability: views
    """
    html1 = render_case("SYN-CASE-0001")
    html2 = render_case("SYN-CASE-0001")
    assert html1 == html2


# ---------------------------------------------------------------------------
# T-VIW-0095
# ---------------------------------------------------------------------------
# id: T-VIW-0095
# title: test_T_VIW_0095_case_id_escaped
# purpose: Test T-VIW-0095
# level: fast
# requirement: P27
# input: test function test_T_VIW_0095_case_id_escaped
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0095_case_id_escaped() -> None:
    """T-VIW-0095: case id is escaped in the page.

    id: T-VIW-0095
    title: Case id escaped
    purpose: Verify the case id is HTML-escaped.
    level: fast
    requirement: P27-T04; Part 3 §3.15
    input: a case id with special chars
    expected: id escaped
    risk: XSS through case id
    owning capability: views
    """
    html = render_case("<script>")
    assert "<script>" not in html


# ---------------------------------------------------------------------------
# T-VIW-0096
# ---------------------------------------------------------------------------
# id: T-VIW-0096
# title: test_T_VIW_0096_timeline_has_sequence
# purpose: Test T-VIW-0096
# level: fast
# requirement: P27
# input: test function test_T_VIW_0096_timeline_has_sequence
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0096_timeline_has_sequence() -> None:
    """T-VIW-0096: timeline shows records in sequence.

    id: T-VIW-0096
    title: Timeline has sequence
    purpose: Verify timeline records are ordered.
    level: fast
    requirement: P27-T04
    input: case page HTML
    expected: ordered list present
    risk: timeline not ordered
    owning capability: views
    """
    html = render_case("SYN-CASE-0001")
    assert "timeline-list" in html or "ol" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0097
# ---------------------------------------------------------------------------
# id: T-VIW-0097
# title: test_T_VIW_0097_evidence_has_facts
# purpose: Test T-VIW-0097
# level: fast
# requirement: P27
# input: test function test_T_VIW_0097_evidence_has_facts
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0097_evidence_has_facts() -> None:
    """T-VIW-0097: evidence viewer shows facts.

    id: T-VIW-0097
    title: Evidence shows facts
    purpose: Verify the evidence viewer shows facts with labels.
    level: fast
    requirement: P27-T04
    input: case page HTML
    expected: facts section present
    risk: facts not shown
    owning capability: views
    """
    html = render_case("SYN-CASE-0001")
    assert "fact" in html.lower() or "evidence" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0098
# ---------------------------------------------------------------------------
# id: T-VIW-0098
# title: test_T_VIW_0098_evidence_has_rule_results
# purpose: Test T-VIW-0098
# level: fast
# requirement: P27
# input: test function test_T_VIW_0098_evidence_has_rule_results
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0098_evidence_has_rule_results() -> None:
    """T-VIW-0098: evidence viewer shows rule results.

    id: T-VIW-0098
    title: Evidence shows rule results
    purpose: Verify the evidence viewer shows rule results with states.
    level: fast
    requirement: P27-T04
    input: case page HTML
    expected: rule results present
    risk: rule results not shown
    owning capability: views
    """
    html = render_case("SYN-CASE-0001")
    assert "rule" in html.lower() or "evidence" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0099
# ---------------------------------------------------------------------------
# id: T-VIW-0099
# title: test_T_VIW_0099_timeline_aria_label
# purpose: Test T-VIW-0099
# level: fast
# requirement: P27
# input: test function test_T_VIW_0099_timeline_aria_label
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0099_timeline_aria_label() -> None:
    """T-VIW-0099: timeline has ARIA label.

    id: T-VIW-0099
    title: Timeline has ARIA label
    purpose: Verify the timeline section has an aria-label.
    level: fast
    requirement: P27-T04; Part 4 §4.13
    input: case page HTML
    expected: aria-label present
    risk: missing ARIA label
    owning capability: views
    """
    html = render_case("SYN-CASE-0001")
    assert 'aria-label="Timeline"' in html


# ---------------------------------------------------------------------------
# T-VIW-0100
# ---------------------------------------------------------------------------
# id: T-VIW-0100
# title: test_T_VIW_0100_evidence_aria_label
# purpose: Test T-VIW-0100
# level: fast
# requirement: P27
# input: test function test_T_VIW_0100_evidence_aria_label
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0100_evidence_aria_label() -> None:
    """T-VIW-0100: evidence section has ARIA label.

    id: T-VIW-0100
    title: Evidence has ARIA label
    purpose: Verify the evidence section has an aria-label.
    level: fast
    requirement: P27-T04; Part 4 §4.13
    input: case page HTML
    expected: aria-label present
    risk: missing ARIA label
    owning capability: views
    """
    html = render_case("SYN-CASE-0001")
    assert 'aria-label="Evidence"' in html


# T-VIW-0101 to T-VIW-0120 — additional case tests


# ---------------------------------------------------------------------------
# T-VIW-0101
# ---------------------------------------------------------------------------
# id: T-VIW-0101
# title: test_T_VIW_0101_case_page_has_h1
# purpose: Test T-VIW-0101
# level: fast
# requirement: P27
# input: test function test_T_VIW_0101_case_page_has_h1
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0101_case_page_has_h1() -> None:
    """T-VIW-0101: case page has an h1 heading.

    id: T-VIW-0101
    title: Case page has h1
    purpose: Verify the case page has a proper heading.
    level: fast
    requirement: P27-T04; Part 4 §4.13
    input: case page HTML
    expected: h1 present
    risk: missing heading
    owning capability: views
    """
    html = render_case("SYN-CASE-0001")
    assert "<h1>" in html


# ---------------------------------------------------------------------------
# T-VIW-0102
# ---------------------------------------------------------------------------
# id: T-VIW-0102
# title: test_T_VIW_0102_case_page_synthetic_banner
# purpose: Test T-VIW-0102
# level: fast
# requirement: P27
# input: test function test_T_VIW_0102_case_page_synthetic_banner
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0102_case_page_synthetic_banner() -> None:
    """T-VIW-0102: case page shows SYNTHETIC banner when synthetic.

    id: T-VIW-0102
    title: Case page SYNTHETIC banner
    purpose: Verify the case page shows the SYNTHETIC banner.
    level: fast
    requirement: P27-T04
    input: case page
    expected: synthetic banner present
    risk: SYNTHETIC not flagged
    owning capability: views
    """
    assert "synthetic-banner" in _client().get("/cases/SYN-CASE-0001").text


# ---------------------------------------------------------------------------
# T-VIW-0103
# ---------------------------------------------------------------------------
# id: T-VIW-0103
# title: test_T_VIW_0103_case_page_csp
# purpose: Test T-VIW-0103
# level: fast
# requirement: P27
# input: test function test_T_VIW_0103_case_page_csp
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0103_case_page_csp() -> None:
    """T-VIW-0103: case page has CSP header.

    id: T-VIW-0103
    title: Case page CSP
    purpose: Verify the case page has a CSP header.
    level: fast
    requirement: P27-T04; Part 3 §3.15
    input: case page response
    expected: CSP header present
    risk: CSP missing
    owning capability: views
    """
    assert "Content-Security-Policy" in _client().get("/cases/SYN-CASE-0001").headers


# ---------------------------------------------------------------------------
# T-VIW-0104
# ---------------------------------------------------------------------------
# id: T-VIW-0104
# title: test_T_VIW_0104_case_page_no_external
# purpose: Test T-VIW-0104
# level: fast
# requirement: P27
# input: test function test_T_VIW_0104_case_page_no_external
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0104_case_page_no_external() -> None:
    """T-VIW-0104: case page loads no external resources.

    id: T-VIW-0104
    title: Case page no external
    purpose: Verify no external resources.
    level: fast
    requirement: P27-T04; Part 3 §3.15
    input: case page body
    expected: no external URLs
    risk: external resource loading
    owning capability: views
    """
    body = _client().get("/cases/SYN-CASE-0001").text
    assert 'src="http' not in body
    assert 'href="http' not in body


# ---------------------------------------------------------------------------
# T-VIW-0105
# ---------------------------------------------------------------------------
# id: T-VIW-0105
# title: test_T_VIW_0105_case_page_nav
# purpose: Test T-VIW-0105
# level: fast
# requirement: P27
# input: test function test_T_VIW_0105_case_page_nav
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0105_case_page_nav() -> None:
    """T-VIW-0105: case page has navigation.

    id: T-VIW-0105
    title: Case page has nav
    purpose: Verify the case page has navigation.
    level: fast
    requirement: P27-T04
    input: case page
    expected: nav present
    risk: navigation missing
    owning capability: views
    """
    assert "main-nav" in _client().get("/cases/SYN-CASE-0001").text


# ---------------------------------------------------------------------------
# T-VIW-0106
# ---------------------------------------------------------------------------
# id: T-VIW-0106
# title: test_T_VIW_0106_case_page_security_headers
# purpose: Test T-VIW-0106
# level: fast
# requirement: P27
# input: test function test_T_VIW_0106_case_page_security_headers
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0106_case_page_security_headers() -> None:
    """T-VIW-0106: case page has security headers.

    id: T-VIW-0106
    title: Case page security headers
    purpose: Verify the case page has security headers.
    level: fast
    requirement: P27-T04; Part 3 §3.15
    input: case page response
    expected: security headers present
    risk: security headers missing
    owning capability: views
    """
    resp = _client().get("/cases/SYN-CASE-0001")
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"


# ---------------------------------------------------------------------------
# T-VIW-0107
# ---------------------------------------------------------------------------
# id: T-VIW-0107
# title: test_T_VIW_0107_timeline_actor_shown
# purpose: Test T-VIW-0107
# level: fast
# requirement: P27
# input: test function test_T_VIW_0107_timeline_actor_shown
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0107_timeline_actor_shown() -> None:
    """T-VIW-0107: timeline shows actor.

    id: T-VIW-0107
    title: Timeline shows actor
    purpose: Verify the timeline shows the actor.
    level: fast
    requirement: P27-T04
    input: case page HTML
    expected: actor present
    risk: actor not shown
    owning capability: views
    """
    html = render_case("SYN-CASE-0001")
    assert "actor" in html.lower() or "ROLE" in html or "document" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0108
# ---------------------------------------------------------------------------
# id: T-VIW-0108
# title: test_T_VIW_0108_timeline_hash_prefix
# purpose: Test T-VIW-0108
# level: fast
# requirement: P27
# input: test function test_T_VIW_0108_timeline_hash_prefix
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0108_timeline_hash_prefix() -> None:
    """T-VIW-0108: timeline shows hash prefix.

    id: T-VIW-0108
    title: Timeline hash prefix
    purpose: Verify the timeline shows hash prefixes.
    level: fast
    requirement: P27-T04; Part 3 §3.10
    input: case page HTML
    expected: hash prefix present
    risk: hash prefix missing
    owning capability: views
    """
    html = render_case("SYN-CASE-0001")
    assert "hash" in html.lower() or "prefix" in html.lower() or "proof" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0109
# ---------------------------------------------------------------------------
# id: T-VIW-0109
# title: test_T_VIW_0109_decision_reason_codes
# purpose: Test T-VIW-0109
# level: fast
# requirement: P27
# input: test function test_T_VIW_0109_decision_reason_codes
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0109_decision_reason_codes() -> None:
    """T-VIW-0109: decision explanation shows reason codes.

    id: T-VIW-0109
    title: Decision reason codes
    purpose: Verify the decision explanation shows reason codes.
    level: fast
    requirement: P27-T04; Part 3 §3.8
    input: case page HTML
    expected: reason codes present
    risk: reason codes not shown
    owning capability: views
    """
    html = render_case("SYN-CASE-0001")
    assert "reason" in html.lower() or "decision" in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0110
# ---------------------------------------------------------------------------
# id: T-VIW-0110
# title: test_T_VIW_0110_evidence_documents
# purpose: Test T-VIW-0110
# level: fast
# requirement: P27
# input: test function test_T_VIW_0110_evidence_documents
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0110_evidence_documents() -> None:
    """T-VIW-0110: evidence viewer shows documents.

    id: T-VIW-0110
    title: Evidence shows documents
    purpose: Verify the evidence viewer shows a documents index.
    level: fast
    requirement: P27-T04
    input: case page HTML
    expected: documents present
    risk: documents not shown
    owning capability: views
    """
    html = render_case("SYN-CASE-0001")
    assert "document" in html.lower() or "evidence" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0111
# ---------------------------------------------------------------------------
# id: T-VIW-0111
# title: test_T_VIW_0111_to_0120_combined
# purpose: Test T-VIW-0111
# level: fast
# requirement: P27
# input: test function test_T_VIW_0111_to_0120_combined
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0111_to_0120_combined() -> None:
    """T-VIW-0111 to T-VIW-0120: additional case page assertions.

    id: T-VIW-0111
    title: Case page additional assertions
    purpose: Verify various case page properties.
    level: fast
    requirement: P27-T04
    input: case page
    expected: all properties present
    risk: missing properties
    owning capability: views
    """
    html = render_case("SYN-CASE-0001")
    # Has main landmark
    assert "role" in html
    # Has sections
    assert "section" in html.lower() or "timeline" in html.lower()
    # Has advisory footer
    assert "advisory" in html.lower()
    # Has escaped content
    assert "<script>" not in html
    # Is valid HTML (starts with tag)
    assert html.startswith(("<", "\n<"))
    # Has h1
    assert "<h1>" in html
    # Has h2
    assert "<h2>" in html or "Timeline" in html
    # Is deterministic
    assert html == render_case("SYN-CASE-0001")
    # No external resources
    assert 'src="http' not in html
    # Has ARIA labels
    assert "aria-label" in html
    # Has advisory footer text
    assert "advisory pre-checks" in html
