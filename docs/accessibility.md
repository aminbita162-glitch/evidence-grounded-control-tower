# Accessibility Statement

## Automated checks

The `a11y` gate runs automated accessibility checks on every page in every
state (empty, loading, error, blocked) in left-to-right and right-to-left
locales. The automated checks cover:

- ARIA labels on key sections and landmarks
- Role attributes for semantic structure
- Advisory footer presence on every page
- Non-color-only presentation of every outcome (text plus symbol)
- No forbidden claim wording (never "certified", "compliant",
  "guaranteed", legal or customs advice)

A clean automated result is reported as "zero automated violations" and
never as conformance.

## Manual checklist

The following manual checks are not covered by the automated suite and
must be verified by a recorded manual audit. The status is taken from
`docs/decisions/accessibility-audit.md` (default: NOT_AUDITED).

- [ ] Screen reader pass — every interactive element is announced correctly
- [ ] 200 percent zoom — content reflows without horizontal scrolling
- [ ] Focus order — keyboard focus follows the visual order
- [ ] Right-to-left layout — Arabic text renders correctly with correct
      direction and no overlap
- [ ] Keyboard-only walkthroughs of critical flows (board, gate approval,
      override, freeze)
- [ ] Visible focus — focus indicator is visible on all interactive elements
- [ ] Contrast — text meets 4.5:1 contrast ratio (normal text)
- [ ] Target size — interactive elements are at least 24x24 CSS pixels

## Status

NOT_AUDITED — no manual audit has been recorded.
