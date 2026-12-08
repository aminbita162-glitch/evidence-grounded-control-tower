# Final Audit — Evaluation Team (P36-T03)

Auditor: the evaluation team rerun. This is the third of the three final
audits of Phase 36; the agent audit is P36-T01 and the owner checklist is
P36-T02. Per the directive, every gate from T01 was re-run, each through
the catalogue dispatch, and its command and exit code recorded here.

The rerun took place at commit `cce1930` on branch
`phase/36-final-triple-audit`, after the P36 scope exemption (P36-T06)
landed: until that exemption exists the scope gate reports the phase's
own ledger file (`docs/ledger/P36.md`) as outside the `Files:` fence, so
an earlier rerun recorded scope exit 1 and the audit was repeated once
the fence was complete. In this run every gate exited 0; the working
tree was clean after the run. The one deviation from the directive's
task numbering — the T03 audit running after T04–T06, with this commit
landed after `chore(scope): add P36 exemption [P36-T06]` — is recorded in
the phase report.

| gate | command | exit |
|---|---|---|
| format | `.venv/bin/python -m tools.gate run format` | 0 |
| lint | `.venv/bin/python -m tools.gate run lint` | 0 |
| types | `.venv/bin/python -m tools.gate run types` | 0 |
| unit | `.venv/bin/python -m tools.gate run unit` | 0 |
| selftest | `.venv/bin/python -m tools.gate run selftest` | 0 |
| state | `.venv/bin/python -m tools.gate run state` | 0 |
| docs | `.venv/bin/python -m tools.gate run docs` | 0 |
| hygiene | `.venv/bin/python -m tools.gate run hygiene` | 0 |
| secrets | `.venv/bin/python -m tools.gate run secrets` | 0 |
| security | `.venv/bin/python -m tools.gate run security` | 0 |
| deps | `.venv/bin/python -m tools.gate run deps` | 0 |
| license | `.venv/bin/python -m tools.gate run license` | 0 |
| protect | `.venv/bin/python -m tools.gate run protect` | 0 |
| directive | `.venv/bin/python -m tools.gate run directive` | 0 |
| scope | `.venv/bin/python -m tools.gate run scope` | 0 |
| chain | `.venv/bin/python -m tools.gate run chain` | 0 |
| index | `.venv/bin/python -m tools.gate run index` | 0 |
| risk | `.venv/bin/python -m tools.gate run risk` | 0 |
| data | `.venv/bin/python -m tools.gate run data` | 0 |
| labels | `.venv/bin/python -m tools.gate run labels` | 0 |
| arch | `.venv/bin/python -m tools.gate run arch` | 0 |
| generated-files | `.venv/bin/python -m tools.gate run generated-files` | 0 |
| contract | `.venv/bin/python -m tools.gate run contract` | 0 |
| property | `.venv/bin/python -m tools.gate run property` | 0 |
| mutation | `.venv/bin/python -m tools.gate run mutation` | 0 |
| integration | `.venv/bin/python -m tools.gate run integration` | 0 |
| migration | `.venv/bin/python -m tools.gate run migration` | 0 |
| replay | `.venv/bin/python -m tools.gate run replay` | 0 |
| differential | `.venv/bin/python -m tools.gate run differential` | 0 |
| metamorphic | `.venv/bin/python -m tools.gate run metamorphic` | 0 |
| perf | `.venv/bin/python -m tools.gate run perf` | 0 |
| containment | `.venv/bin/python -m tools.gate run containment` | 0 |
| fuzz | `.venv/bin/python -m tools.gate run fuzz` | 0 |
| eval | `.venv/bin/python -m tools.gate run eval` | 0 |
| e2e | `.venv/bin/python -m tools.gate run e2e` | 0 |
| trace | `.venv/bin/python -m tools.gate run trace` | 0 |
| chaos | `.venv/bin/python -m tools.gate run chaos` | 0 |
| leakage | `.venv/bin/python -m tools.gate run leakage` | 0 |
| restore | `.venv/bin/python -m tools.gate run restore` | 0 |
| image | `.venv/bin/python -m tools.gate run image` | 0 |
| a11y | `.venv/bin/python -m tools.gate run a11y` | 0 |
| soak | `.venv/bin/python -m tools.gate run soak` | 0 |
| fixscope | `.venv/bin/python -m tools.gate run fixscope` | 0 |
| audit | `.venv/bin/python -m tools.gate run audit` | 0 |
| claims | `.venv/bin/python -m tools.gate run claims` | 0 |
| isolation | `.venv/bin/python -m tools.gate run isolation` | 0 |
| packverify | `.venv/bin/python -m tools.gate run packverify` | 0 |

47 of 47 gates exited 0.
