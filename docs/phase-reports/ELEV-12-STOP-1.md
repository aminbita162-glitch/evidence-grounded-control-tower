# ELEV-12 STOP Report — Item 1 requires an unavailable model checker (TLC)

## Phase and task

- Phase: ELEV-12 (Elevation Phase — Twelve Exceptional High-Assurance Items)
- Task: Item 1 — Full TLA+ / PlusCal model of Orchestrator + continuous model
  checking (Group A, first item; blocks Group A and therefore the entire
  phase ordering).

## Condition (rule)

- Agent instructions: "You never guess. You never assume. You never invent."
  and "Any ambiguity that affects an acceptance line is a STOP. Any action
  not listed is a STOP."
- Item 1 acceptance line: "TLC exits 0 on committed spec."
- Item 1 task: "check_orchestrator.py runs TLC, hashes the .tla file, and
  writes Evidence..."
- Global rule: "No new third-party dependencies. Use only what is already in
  pyproject.toml / uv.lock (cryptography, z3-solver, etc.)."
- Allowlist for Item 1 permits adding only: tools/formal/orchestrator.tla,
  tools/formal/orchestrator.cfg, tools/formal/check_orchestrator.py,
  test-house/formal/test_orchestrator_model.py,
  docs/formal/orchestrator-model.md. No TLC binary/JAR is listed.

## What happened (evidence)

Running TLC requires (a) a Java runtime and (b) the TLA+ Tools JAR
(tla2tools.jar). Neither exists:

- `java -version` → "Unable to locate a Java Runtime." (/usr/bin/java is the
  macOS stub only).
- `which tlc` → not found.
- `find / ... -iname '*tla2*'` over the repo, home, /opt, /usr/local,
  ~/Downloads, ~/Library → no tla2tools.jar anywhere.
- `pyproject.toml` / `uv.lock` dependencies: pyyaml, pydantic, rfc8785,
  sqlalchemy, alembic, asyncpg, cryptography, httpx, opentelemetry-sdk,
  fastapi, uvicorn, ortools, z3-solver, pypdf, python-docx, openpyxl — no
  TLA+/TLC artifact, no JVM dependency. (z3-solver 5.3.3.0 IS available and
  verified importable.)
- `.github/workflows/` contains no Java/TLA setup step, so remote CI cannot
  run TLC either.
- directive.txt references formal artifacts only as "existing TLA+ / Z3
  artifacts" (line 76, tools/formal/bind.py, P-series); no phase ever
  installed TLC. tools/formal/ contains only bind.py.

Consequences:

- Installing a JDK or downloading tla2tools.jar is an unlisted system/file
  change and a new third-party dependency — both forbidden by the immutable
  rules, so Item 1 cannot be completed inside the allowlist.
- The acceptance line "TLC exits 0 on committed spec" cannot be met on this
  host or in CI as configured.
- Group A ordering rule ("All must exit 0 before starting the next group")
  blocks Items 2, 9, 10 and hence all subsequent groups until resolved.

## Attempts / why workarounds do not apply

- A Z3-based formal model (z3-solver is in uv.lock) could satisfy the spirit
  of the item, but the directive explicitly names TLA+ / PlusCal and TLC;
  substituting a different formalism is inventing work outside the
  instructions, not a permitted fix.
- Skipping TLC locally and running it only in CI is not possible: CI has no
  Java either, and the acceptance line is not conditional.
- Fetching tla2tools.jar at runtime inside check_orchestrator.py would add a
  network-download dependency and an unlisted artifact, violating the
  dependency and allowlist rules.

## Entry verification (performed before the STOP)

- Branch elev-12-high-assurance created from main (f6e9931), matching
  origin/main; tree clean.
- STATE.json: last_completed_phase P39, awaiting_merge_phase null,
  directive_hash 806c161c... (matches expected), previous_merge_hash afc13d9.
- Prior non-phase PRs (#46–#49) all MERGED.

## Owner options (each requires an explicit revised instruction)

1. Install a JDK (e.g. Temurin 21) on this host and provide a pinned
   tla2tools.jar (e.g. under a path the owner designates), and amend the
   Item 1 allowlist to name the JAR location/registration plus a CI Java
   setup step. Then ELEV-12 can proceed exactly as written.
2. Rewrite Item 1 to use Z3 (already in uv.lock) for the formal model and
   continuous checking, replacing TLA+/TLC throughout the item text. No
   system change needed; deterministic and CI-safe.
3. Drop Item 1 (and renumber/adjust Group A ordering) — remaining 11 items
   are unaffected by this blocker.

## Untouched

- No task work started; no Item files created; directive.txt, STATE.json,
  protected hashes, ledger, README all untouched; nothing pushed.

## STOP line

STOP | ELEV-12 | ITEM1_TLC_UNAVAILABLE | expected: TLC (TLA+ model checker) runnable to verify committed spec | observed: no Java runtime (macOS stub only), no tla2tools.jar in repo/uv.lock/system, CI has no Java setup; acquisition forbidden by allowlist + no-new-dependencies rule | command: java -version exit: 1 | HEAD: f6e993136b01c8cdb3f446cf320ec06f5654b545 | branch: elev-12-high-assurance | dirty: none | evidence: docs/phase-reports/ELEV-12-STOP-1.md | owner_action: choose option 1 (install JDK + pinned TLC JAR + CI step + allowlist amendment), 2 (rewrite Item 1 to Z3), or 3 (drop Item 1), and re-issue the elevation instruction
