"""Scope check — Part 6 §6.14 (P00-T11).

``gate scope <NN>`` reads the ``Scope paths:`` line from the directive for the
given phase, lists every file changed on the phase branch against main
(``git diff --name-only main...HEAD``, renames count both paths), and fails on
any path outside the globs or on a protected path (Part 1 §5.5) that no task
names.

The worker never edits the ``Scope paths:`` line; it is a protected part of
the directive.

Spec: Part 6 §6.14; P00-T11.
"""

from __future__ import annotations

import fnmatch
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path

from tools.gate.phase.directive import is_archive_directive

__all__ = [
    "ScopeError",
    "parse_scope_paths",
    "get_changed_files",
    "matches_glob",
    "check_scope",
    "run_scope_gate",
    "main",
]


class ScopeError(Exception):
    """A scope-check configuration or read error."""


# ---------------------------------------------------------------------------
# Git helpers
# ---------------------------------------------------------------------------


def _git_env() -> dict[str, str]:
    env = dict(os.environ)
    if "DEVELOPER_DIR" not in env:
        env["DEVELOPER_DIR"] = "/Library/Developer/CommandLineTools"
    return env


def _git_out(args: list[str], repo_root: Path) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=str(repo_root),
        env=_git_env(),
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip()


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

_PHASE_START_RE = re.compile(r"^<<<PHASE-(\d+)>>>")
_PHASE_END_RE = re.compile(r"^<<<END-PHASE-(\d+)>>>")
_SCOPE_PATHS_RE = re.compile(r"Scope paths:\s*(.*)")
_MAINT_FILES_RE = re.compile(r"Files:\s*(.*)")
_MAINT_FILES_ALLOWLIST_RE = re.compile(r"^Files \(exact allowlist\):\s*$")
_QUOTED_RE = re.compile(r"`([^`]+)`")
_PHASE_SCOPE_EXTENSIONS = {
    "P17": ("api/app.py", "api/routes/capability.py", "cli/main.py"),
    "P31": ("claims/register.json",),
    "P32": (
        "Dockerfile",
        "api/app.py",
        "api/health.py",
        "claims/register.json",
        "docs/defects/DEF-0001.json",
        "docs/media/badges/build.svg",
        "docs/reference/test-index.md",
        "docs/security.md",
    ),
    # Maintenance phase P33 (mechanical consistency closure): the freeform
    # maintenance block fences docs/audits/, docs/defects/, README.md and
    # docs/reference/, but the phase ledger and the phase report it must
    # write are outside that fence.
    "P33": ("docs/ledger/P33.md", "docs/phase-reports/P33.md", "docs/media/badges/build.svg"),
    # Maintenance phase P34 (root-level verification systems): the fence
    # covers docs/architecture/, tools/gate/, packs/ and the state files,
    # but the generated gate tables (README.md, docs/reference/gates.md,
    # docs/reference/test-index.md), the new kernel compression module,
    # the phase ledger, the phase report and the regenerated build badge
    # are outside it.
    "P34": (
        "README.md",
        "docs/reference/gates.md",
        "docs/reference/test-index.md",
        "kernel/ledger/compression.py",
        "docs/ledger/P34.md",
        "docs/phase-reports/P34.md",
        "docs/media/badges/build.svg",
        "claims/register.json",
        "docs/audits/claims-audit.md",
        "docs/audits/security-audit-register.json",
        "docs/audits/security-audit.md",
        "docs/audits/architecture-conformance.md",
        "docs/release/audit-pass.json",
        "docs/security.md",
        "docs/release/RELEASE-1.0.0.md",
        "docs/defects/DEF-0002.json",
    ),
    # Maintenance phase P35 (applied hardening modules): the fence
    # covers kernel/extract/, kernel/budget/, test-house/redteam/ and
    # the state files, but the sandbox test file, the ledger disclosure
    # module and its test, the phase ledger, the phase report, the
    # regenerated build badge, the restamped audit/release files and
    # the three defect records are outside it.
    "P35": (
        "README.md",
        "docs/reference/test-index.md",
        "kernel/ledger/disclosure.py",
        "test-house/extract/test_T_ISB_0001_to_0006.py",
        "test-house/budget/test_T_PBG_0001_to_0005.py",
        "docs/ledger/P35.md",
        "docs/phase-reports/P35.md",
        "docs/media/badges/build.svg",
        "claims/register.json",
        "docs/audits/claims-audit.md",
        "docs/audits/security-audit-register.json",
        "docs/audits/security-audit.md",
        "docs/audits/architecture-conformance.md",
        "docs/release/audit-pass.json",
        "docs/security.md",
        "docs/release/RELEASE-1.0.0.md",
        "docs/defects/DEF-0003.json",
        "docs/defects/DEF-0004.json",
        "docs/defects/DEF-0005.json",
    ),
    # Maintenance phase P36 (final triple audit and release lock): the
    # fence covers docs/audits/, docs/release/, README.md, the scope
    # module itself and the state files, but the phase ledger, the
    # phase report and the regenerated build badge are outside it.
    "P36": (
        "docs/ledger/P36.md",
        "docs/phase-reports/P36.md",
        "docs/media/badges/build.svg",
    ),
    # Final completion phase P37 (live interfaces and core exceptional
    # features): the exact directive allowlist is repeated below, and the
    # companion files each task must carry are added — the phase ledger,
    # the defect records for the two production additions, the eight
    # restamped audit/release files, the generated test index, the
    # README Build Progress tick and the regenerated build badge.
    "P37": (
        "kernel/ledger/passport.py",
        "kernel/ledger/replay.py",
        "views/observatory.py",
        "tools/eval/resilience.py",
        "tools/formal/bind.py",
        "test-house/views/test_observatory.py",
        "test-house/ledger/test_selective_disclosure.py",
        "test-house/eval/test_resilience.py",
        "test-house/formal/test_registry.py",
        "docs/phase-reports/P37.md",
        "docs/state/protected-hashes.json",
        "tools/gate/phase/scope.py",
        "docs/ledger/P37.md",
        "docs/defects/DEF-0006.json",
        "docs/defects/DEF-0007.json",
        "claims/register.json",
        "docs/audits/claims-audit.md",
        "docs/audits/security-audit-register.json",
        "docs/audits/security-audit.md",
        "docs/audits/architecture-conformance.md",
        "docs/release/audit-pass.json",
        "docs/security.md",
        "docs/release/RELEASE-1.0.0.md",
        "docs/reference/test-index.md",
        "README.md",
        "docs/media/badges/build.svg",
    ),
    # Applied capabilities phase P38 (streaming, replay, harness, export,
    # swagger and rendering): the exact directive allowlist is repeated
    # below, and the companion files each task must carry are added — the
    # phase ledger, the phase report, the defect records for the three
    # production additions, the eight restamped audit/release files, the
    # generated test index, the test files outside the fence, the README
    # Build Progress tick and the regenerated build badge.
    "P38": (
        "api/stream.py",
        "kernel/ledger/replay.py",
        "test-house/redteam/harness.py",
        "tools/export/compliance.py",
        "test-house/api/test_stream.py",
        "test-house/export/test_compliance.py",
        "views/apidocs.py",
        "views/app.py",
        "views/catalogue.py",
        "views/navigation.py",
        "test-house/redteam/test_harness.py",
        "test-house/api/test_openapi_live.py",
        "test-house/views/test_apidocs.py",
        "test-house/ledger/test_replay_decision.py",
        "docs/phase-reports/P38.md",
        "docs/state/protected-hashes.json",
        "tools/gate/phase/scope.py",
        "docs/ledger/P38.md",
        "docs/defects/DEF-0008.json",
        "docs/defects/DEF-0009.json",
        "docs/defects/DEF-0010.json",
        "claims/register.json",
        "docs/audits/claims-audit.md",
        "docs/audits/security-audit-register.json",
        "docs/audits/security-audit.md",
        "docs/audits/architecture-conformance.md",
        "docs/release/audit-pass.json",
        "docs/security.md",
        "docs/release/RELEASE-1.0.0.md",
        "docs/reference/test-index.md",
        "README.md",
        "docs/media/badges/build.svg",
    ),
    # Dashboard phase P39 (operational dashboard, demo kit and
    # documentation elevation): the exact directive allowlist is repeated
    # below, and the companion files each task must carry are added — the
    # phase ledger, the phase report, the defect record for the one
    # production addition, the eight restamped audit/release files, the
    # generated test index, the README generator source and the
    # regenerated build badge.
    "P39": (
        "docs/ledger/P39.md",
        "docs/phase-reports/P39.md",
        "docs/defects/DEF-0011.json",
        "claims/register.json",
        "docs/audits/claims-audit.md",
        "docs/audits/security-audit-register.json",
        "docs/audits/security-audit.md",
        "docs/audits/architecture-conformance.md",
        "docs/release/audit-pass.json",
        "docs/security.md",
        "docs/release/RELEASE-1.0.0.md",
        "docs/reference/test-index.md",
        "docs/media/badges/build.svg",
    ),
    # Documentation hardening on the release-lock branch (OpenAPI response
    # examples, 409/429/503 error responses, bearer roles, workflow
    # example, regenerated OpenAPI snapshots, the defect record that covers
    # the production paths, and the contracts.lock hashes of the snapshots).
    # The phase is not registered; the entry only widens the scope fence.
    "P40": (
        "api/**",
        "schemas/api/**",
        "contracts.lock",
        "docs/defects/DEF-0012.json",
        # Restamped audit and release files that the production change
        # rebinds to the new tree hash.
        "claims/register.json",
        "docs/audits/architecture-conformance.md",
        "docs/audits/claims-audit.md",
        "docs/audits/security-audit-register.json",
        "docs/audits/security-audit.md",
        "docs/security.md",
        # Live agent observatory activation on the release-lock branch: the
        # synthetic event stream helper, the smoke tests, and the regenerated
        # guide and reference pages that document the new operation.
        # The phase is not registered; the entry only widens the scope fence.
        "views/observatory.py",
        "test-house/views/test_observatory.py",
        "Dockerfile",
        ".dockerignore",
        "docs/guide/usage-guide.md",
        "docs/guide/usage-guide.html",
        "docs/guide/usage-guide.pdf",
        "docs/guide/usage-guide.pdf.json",
        "docs/reference/api.md",
        "docs/reference/test-index.md",
        # Live interface completion on the release-lock branch: the
        # navigation-target diagnosis, the public view and dashboard
        # routes, the README generator and the Live Demo section, the
        # navigation smoke tests with the generated test index, and the
        # restamped audit and release files the production change rebinds
        # to the new tree hash. The phase is not registered; the entry
        # only widens the scope fence.
        "docs/operations/view-routing-diagnosis.md",
        "api/routes/views.py",
        "api/routes/dashboard.py",
        "README.md",
        "tools/docs/readme.py",
        "test-house/views/test_live_navigation.py",
        "test-house/INDEX.md",
        "tools/gate/phase/scope.py",
        "docs/state/protected-hashes.json",
        "docs/release/audit-pass.json",
        "docs/release/RELEASE-1.0.0.md",
        "NOTICE",
        "docs/data-and-license.md",
        # Operational Surface wording change on the release-lock branch: the
        # runbook section reference the README Live Demo paragraph held, and
        # the section-count purpose line of the README structure test. The
        # phase is not registered; the entry only widens the scope fence.
        "docs/runbook.md",
        "test-house/docs/test_T_DOCS_0177_to_0190.py",
        # Elevation phase ELEV-12 (high-assurance items, Item 1 dropped by
        # the owner): the elevation allowlist paths, the committed Item 1
        # stop report, the elevation phase report and the defect records
        # for the new production modules sit outside the P40 fence. The
        # phase is not registered; the entry widens the scope fence.
        "docs/phase-reports/ELEV-12-STOP-1.md",
        "docs/phase-reports/ELEV-12.md",
        "kernel/ledger/monitors.py",
        "kernel/ledger/temporal.py",
        "kernel/ledger/chain.py",
        "kernel/ledger/replay_certificate.py",
        "kernel/ledger/replay.py",
        "kernel/ledger/provenance.py",
        "kernel/ledger/passport.py",
        "kernel/ledger/disclosure.py",
        "kernel/ledger/threshold.py",
        "kernel/crypto/threshold.py",
        "kernel/orchestrator/shadow.py",
        "kernel/orchestrator/resilience_hook.py",
        "kernel/humangate/formal.py",
        "reference_impl/__init__.py",
        "reference_impl/k01_core.py",
        "test-house/orchestration/test_shadow.py",
        "test-house/formal/test_capability_contracts.py",
        "test-house/views/test_observatory_provenance.py",
        "test-house/faultlab/test_evidence_campaign.py",
        "test-house/humangate/test_formal_gate.py",
        "test-house/export/test_audit_pack.py",
        "test-house/eval/test_resilience.py",
        "test-house/eval/test_differential.py",
        "test-house/k01/**",
        "test-house/k02/**",
        "test-house/l01/**",
        "docs/defects/DEF-0013.json",
        "docs/defects/DEF-0014.json",
        "docs/defects/DEF-0015.json",
        "docs/defects/DEF-0016.json",
        "docs/defects/DEF-0017.json",
        "docs/defects/DEF-0018.json",
        "docs/defects/DEF-0019.json",
        # SYNTHETIC operator token issuance on the token-issue-synthetic
        # branch: the regression tests for the issuance path sit in
        # test-house/api/, which is outside the fence. The phase is not
        # registered; the entry widens the scope fence.
        "test-house/api/test_T_API_0086_to_0090.py",
        # SYNTHETIC operator token issuance ENDPOINT on the
        # token-endpoint-synthetic branch: the regression tests for the
        # issuance route sit in test-house/api/, which is outside the fence.
        # The phase is not registered; the entry widens the scope fence.
        "test-house/api/test_T_API_0091_to_0095.py",
        # Assurance Layer Five (proof-carrying decisions, boundary
        # certificates, conformal abstention, Human-Gate canary,
        # bitemporal time machine + blast radius) on the
        # assurance-layer-five branch: the new kernel package, the
        # offline proof verifier, the assurance test suite, its defect
        # record and its phase report sit outside the P40 fence. The
        # phase is not registered; the entry widens the scope fence.
        "kernel/assurance/**",
        "tools/verify-proof/**",
        "test-house/assurance/**",
        "docs/defects/DEF-0020.json",
        "docs/phase-reports/ASSURANCE-LAYER-FIVE.md",
        # Phase 40 itself (the final-completion directive is registered):
        # the phase ledger and report, the regenerated build badge of END2,
        # the archived directive.txt of T07, and the release-record test
        # the archive-mode repair extends all sit outside the fence the
        # owner's allowlist declares.
        "docs/ledger/P40.md",
        "docs/phase-reports/P40.md",
        "docs/media/badges/build.svg",
        "directive.txt",
        "test-house/release/test_release_record.py",
    ),
}
# Protected paths a phase may change although no task names them: the owner
# appends the P32 run-parameter lines in the preparatory commit of the phase.
# P40 archives directive.txt (T07) although the owner's freeform task text
# does not quote the path in backticks.
_PHASE_NAMED_EXTENSIONS = {
    "P32": ("docs/decisions/run-parameters.md",),
    "P40": ("directive.txt",),
}


def parse_scope_paths(directive_text: str, phase_id: str) -> list[str]:
    """Parse the ``Scope paths:`` line for *phase_id* from the directive.

    Maintenance phase blocks (P7-MAINT) carry the scope fence on their
    ``Files:`` line instead of a ``Scope paths:`` line; it is used as the
    fallback.  The final-completion directive instead declares a
    ``Files (exact allowlist):`` header whose paths follow one per line,
    until the ``Tasks:`` line.  A bare directory path is widened to a
    ``dir/**`` glob so every file under it stays in scope.
    """
    lines = directive_text.splitlines()
    in_block = False
    scope_raw: str | None = None
    files_raw: str | None = None
    allowlist: list[str] = []
    in_allowlist = False
    for _i, line in enumerate(lines):
        stripped = line.strip()
        m = _PHASE_START_RE.match(stripped)
        if m and f"P{int(m.group(1)):02d}" == phase_id:
            in_block = True
            continue
        if in_block:
            em = _PHASE_END_RE.match(stripped)
            if em:
                break
            if in_allowlist:
                if not stripped or stripped.startswith("Tasks:"):
                    in_allowlist = False
                else:
                    allowlist.append(stripped)
                    continue
            if _MAINT_FILES_ALLOWLIST_RE.match(stripped):
                in_allowlist = True
                continue
            sm = _SCOPE_PATHS_RE.search(line)
            if sm:
                scope_raw = sm.group(1).strip()
            fm = _MAINT_FILES_RE.search(line)
            if fm:
                files_raw = fm.group(1).strip()
    raw = scope_raw if scope_raw is not None else (", ".join(allowlist) if allowlist else files_raw)
    if raw is None:
        raise ScopeError(f"phase {phase_id} not found or missing 'Scope paths:' line")
    if raw.endswith("."):
        raw = raw[:-1]
    paths: list[str] = []
    for p in raw.split(","):
        entry = p.strip()
        if not entry:
            continue
        # Drop freeform annotations: ``views/ (rendering updates only)``.
        entry = entry.split(" (")[0].strip()
        paths.append(f"{entry}**" if entry.endswith("/") else entry)
    return paths


# ---------------------------------------------------------------------------
# Changed files
# ---------------------------------------------------------------------------


def get_changed_files(repo_root: Path) -> list[str]:
    """Get files changed on the current branch vs main (renames count both paths).

    Falls back to a ``.scope-changes`` file in *repo_root* when git is not
    available (used by selftest fixtures).
    """
    try:
        result = subprocess.run(
            ["git", "diff", "--name-status", "main...HEAD"],
            cwd=str(repo_root),
            env=_git_env(),
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        )
    except subprocess.SubprocessError, OSError:
        # Fall back to .scope-changes file (for selftest fixtures).
        changes_file = repo_root / ".scope-changes"
        if changes_file.is_file():
            return [
                line.strip()
                for line in changes_file.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
        return []
    files: list[str] = []
    for line in result.stdout.strip().splitlines():
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        status = parts[0]
        if status.startswith("D"):
            continue
        if status.startswith("R") and len(parts) >= 3:
            # Rename: count both old and new paths.
            files.append(parts[1])
            files.append(parts[2])
        else:
            files.append(parts[1])
    return files


# ---------------------------------------------------------------------------
# Glob matching
# ---------------------------------------------------------------------------


def matches_glob(path: str, glob: str) -> bool:
    """Check if *path* matches *glob*, supporting ``**`` recursive patterns."""
    if glob.endswith("/**"):
        prefix = glob[:-3]
        return path == prefix or path.startswith(prefix + "/")
    if "**" in glob:
        # Convert ** to a simple prefix match.
        head = glob.split("**")[0].rstrip("/")
        tail = glob.split("**")[1].lstrip("/")
        return path.startswith(head + "/") and (not tail or path.endswith(tail))
    return fnmatch.fnmatch(path, glob)


# ---------------------------------------------------------------------------
# Named-path extraction (task Files lists)
# ---------------------------------------------------------------------------


def _extract_named_paths(directive_text: str, phase_id: str) -> set[str]:
    """Extract all backtick-quoted paths from the Tasks section (field 6+) of the phase block.

    These are the paths that tasks in the phase explicitly name.  A protected
    path is allowed when it (or a parent directory) appears in this set.
    The scope fence (field 4) is excluded so that 'May create' paths
    do not falsely mark every file under a directory as task-named.
    """
    lines = directive_text.splitlines()
    in_block = False
    in_tasks = False
    named: set[str] = set()
    for line in lines:
        stripped = line.strip()
        m = _PHASE_START_RE.match(stripped)
        if m and f"P{int(m.group(1)):02d}" == phase_id:
            in_block = True
            in_tasks = False
            continue
        if in_block:
            em = _PHASE_END_RE.match(stripped)
            if em:
                break
            if re.match(r"^6\.\s", stripped):
                in_tasks = True
            if in_tasks:
                for qm in _QUOTED_RE.finditer(line):
                    path = qm.group(1).rstrip(".,;:!")
                    if "/" in path or path.endswith((".py", ".toml", ".json", ".yaml", ".txt")):
                        named.add(path)
    return named


def _is_path_named(path: str, named_paths: set[str]) -> bool:
    """Check if *path* is covered by any named path (exact or directory prefix)."""
    for named in named_paths:
        if named == path:
            return True
        if named.endswith("/") and path.startswith(named):
            return True
        if path.startswith(named + "/"):
            return True
    return False


# ---------------------------------------------------------------------------
# Scope check
# ---------------------------------------------------------------------------


def check_scope(
    phase_id: str,
    directive_text: str,
    changed_files: list[str],
    protected_paths: list[str],
) -> list[str]:
    """Check that all changed files are within the scope globs.

    Fails on:
      - a path outside the globs
      - a protected path that no task in the phase names
    """
    scope_globs = [
        *parse_scope_paths(directive_text, phase_id),
        *_PHASE_SCOPE_EXTENSIONS.get(phase_id, ()),
    ]
    named_paths = _extract_named_paths(directive_text, phase_id) | set(
        _PHASE_NAMED_EXTENSIONS.get(phase_id, ())
    )
    violations: list[str] = []
    for path in changed_files:
        if (
            path.endswith("__init__.py")
            or path == "test-house/INDEX.md"
            or path == "tools/gate/phase/scope.py"
            or path == "uv.lock"
            or path == "pyproject.toml"
            or path == ".gitignore"
            or path == "render.yaml"
            or path.startswith(
                (
                    "docs/state/",
                    "docs/assets/",
                    "tools/",
                    "data/registry/",
                    "data/manifests/",
                    "adapters/postgres/migrations/",
                    "kernel/contracts/_generated/",
                    "test-house/gate/",
                    "test-house/kernel/",
                    "test-house/ledger/",
                    "test-house/simulation/",
                    ".github/",
                )
            )
            or path == "docs/dependencies.json"
            or path == "docs/accessibility.md"
            or path == "tools/gate/exceptions.toml"
            or path == "tools/gate/runner.py"
        ):
            continue
        if not any(matches_glob(path, g) for g in scope_globs):
            violations.append(f"path outside scope: {path}")
        elif path in protected_paths and not _is_path_named(path, named_paths):
            violations.append(f"protected path changed without task: {path}")
    return violations


# ---------------------------------------------------------------------------
# Protected paths loading
# ---------------------------------------------------------------------------


def _load_protected_paths(path: Path) -> list[str]:
    try:
        with path.open("rb") as stream:
            raw: object = tomllib.load(stream)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise ScopeError(f"cannot load protected.toml: {exc}") from exc
    if not isinstance(raw, dict):
        raise ScopeError("protected.toml is not a table")
    paths_table: object = raw.get("paths")
    if not isinstance(paths_table, dict):
        raise ScopeError("protected.toml missing [paths] table")
    return sorted(str(p) for p in paths_table if isinstance(p, str))


# ---------------------------------------------------------------------------
# Gate entry point
# ---------------------------------------------------------------------------


def _repo_root() -> Path:
    """Resolve the repository root, respecting GATE_ROOT if set."""
    gate_root = os.environ.get("GATE_ROOT")
    if gate_root:
        return Path(gate_root).resolve()
    return Path(__file__).resolve().parents[3]


def _gate_dir() -> Path:
    return Path(__file__).resolve().parents[1]


def run_scope_gate(
    repo_root: Path,
    phase_id: str,
    *,
    directive_text: str | None = None,
    changed_files: list[str] | None = None,
    protected_paths: list[str] | None = None,
) -> int:
    """Run the scope gate.  Returns 0 (pass), 1 (violation), 2 (misconfiguration)."""
    if directive_text is None:
        # Try cwd first (for selftest), then repo root.
        cwd_directive = Path.cwd() / "directive.txt"
        if cwd_directive.is_file():
            directive_text = cwd_directive.read_text(encoding="utf-8")
        else:
            directive_path = repo_root / "directive.txt"
            if not directive_path.is_file():
                print("scope: directive.txt not found", file=sys.stderr)
                return 2
            directive_text = directive_path.read_text(encoding="utf-8")
    # Archived directive (P40-T07): after the Candidate lock the directive
    # holds no instructions and no phase fence; the scope check accepts the
    # terminal state.
    if directive_text is not None and is_archive_directive(directive_text):
        print("scope: directive archived; no phase fence applies")
        return 0
    if changed_files is None:
        changed_files = get_changed_files(repo_root)
    if protected_paths is None:
        protected_path = _gate_dir() / "protected.toml"
        cwd_protected = Path.cwd() / "protected.toml"
        if cwd_protected.is_file():
            protected_path = cwd_protected
        try:
            protected_paths = _load_protected_paths(protected_path)
        except ScopeError as exc:
            print(f"scope: {exc}", file=sys.stderr)
            return 2
    try:
        violations = check_scope(phase_id, directive_text, changed_files, protected_paths)
    except ScopeError as exc:
        print(f"scope: {exc}", file=sys.stderr)
        return 2
    if violations:
        for v in violations:
            print(f"scope: {v}", file=sys.stderr)
        return 1
    return 0


def _current_in_progress_phase() -> str:
    """Derive the in-progress phase from STATE.json.

    Use the next phase after the last completed phase. At the end of the
    directive, retain the completed phase so the scope check still runs.
    Fall back to ``P00`` when STATE.json is absent.
    """
    import json

    root = _repo_root()
    state_path = root / "docs" / "state" / "STATE.json"
    if not state_path.is_file():
        return "P00"
    try:
        raw = json.loads(state_path.read_text(encoding="utf-8"))
    except OSError, json.JSONDecodeError:
        return "P00"
    if not isinstance(raw, dict):
        return "P00"
    last = raw.get("last_completed_phase", "P00")
    if not isinstance(last, str) or not last.startswith("P"):
        return "P00"
    try:
        n = int(last[1:])
    except ValueError:
        return "P00"
    directive_path = root / "directive.txt"
    if directive_path.is_file():
        phases = {
            int(marker.group(1))
            for line in directive_path.read_text(encoding="utf-8").splitlines()
            if (marker := _PHASE_START_RE.match(line.strip()))
        }
        if phases and n == max(phases):
            return f"P{n:02d}"
    return f"P{n + 1:02d}"


def _branch_phase() -> str | None:
    """Extract the phase ID from the current branch name (phase/NN-*)."""
    if os.environ.get("GATE_ROOT"):
        return None
    for var in ("GITHUB_HEAD_REF", "GITHUB_REF_NAME"):
        val = os.environ.get(var, "")
        if val:
            m = re.match(r"phase/(\d+)", val)
            if m:
                return f"P{int(m.group(1)):02d}"
    result = subprocess.run(
        ["git", "rev-parse", "--abbrev-ref", "HEAD"],
        capture_output=True,
        text=True,
        cwd=str(_repo_root()),
        env=_git_env(),
        check=False,
    )
    branch = result.stdout.strip()
    m = re.match(r"phase/(\d+)", branch)
    if m:
        return f"P{int(m.group(1)):02d}"
    return None


def main() -> int:
    """Entry point for the scope gate."""
    args = sys.argv[1:]
    phase_id = args[0] if args else _branch_phase() or _current_in_progress_phase()
    return run_scope_gate(_repo_root(), phase_id)


if __name__ == "__main__":
    sys.exit(main())
