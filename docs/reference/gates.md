# Gate Table

Generated from `tools/gate/catalogue.toml`. Never edit this file.

| Gate | Cadence | Activates in | Command |
|---|---|---|---|
| `a11y` | P | P27 | `python -m tools.gate.gates.a11y` |
| `arch` | QP | P03 | `python -m tools.gate.gates.arch` |
| `audit` | P | P29 | `python -m tools.gate.gates.audit` |
| `chain` | P | P00 | `python -m tools.gate.gates.chain` |
| `chaos` | P | P10 | `python -m tools.gate.gates.chaos` |
| `claims` | P | P30 | `python -m tools.gate.gates.claims` |
| `containment` | P | P07 | `python -m tools.gate.gates.containment` |
| `contract` | P | P03 | `python -m tools.gate.gates.contract` |
| `data` | P | P02 | `python -m tools.gate.gates.data` |
| `deps` | P | P00 | `python -m tools.gate.gates.deps` |
| `differential` | P | P06 | `python -m tools.gate.gates.differential` |
| `directive` | P | P00 | `python -m tools.gate.gates.directive` |
| `docs` | P | P00 | `python -m tools.gate.gates.docs` |
| `e2e` | P | P09 | `python -m tools.gate.gates.e2e` |
| `eval` | P | P08 | `python -m tools.gate.gates.eval` |
| `fixscope` | P | P28 | `python -m tools.gate.gates.fixscope` |
| `format` | QP | P00 | `ruff format --check` |
| `fuzz` | P | P07 | `python -m tools.gate.gates.fuzz` |
| `generated-files` | P | P03 | `python -m tools.gate.gates.generated_files` |
| `hygiene` | P | P00 | `python -m tools.gate.gates.hygiene` |
| `image` | P | P12 | `python -m tools.gate.gates.image` |
| `index` | P | P00 | `python -m tools.gate.gates.index` |
| `integration` | P | P04 | `python -m tools.gate.gates.integration` |
| `isolation` | QP | P34 | `python -m tools.gate.gates.isolation` |
| `labels` | P | P02 | `python -m tools.gate.gates.labels` |
| `leakage` | P | P11 | `python -m tools.gate.gates.leakage` |
| `license` | P | P00 | `python -m tools.gate.gates.license` |
| `lint` | QP | P00 | `ruff check` |
| `metamorphic` | P | P06 | `python -m tools.gate.gates.metamorphic` |
| `migration` | P | P04 | `python -m tools.gate.gates.migration` |
| `mutation` | P | P03 | `python -m tools.gate.gates.mutation` |
| `packverify` | QP | P34 | `python -m tools.gate.gates.packverify` |
| `perf` | P | P06 | `python -m tools.gate.gates.perf` |
| `property` | P | P03 | `python -m tools.gate.gates.property` |
| `protect` | P | P00 | `python -m tools.gate.gates.protect` |
| `replay` | P | P05 | `python -m tools.gate.gates.replay` |
| `restore` | P | P12 | `python -m tools.gate.gates.restore` |
| `risk` | P | P01 | `python -c "import yaml,sys; d=yaml.safe_load(open('risk-mana` |
| `scope` | P | P00 | `python -m tools.gate.gates.scope` |
| `secrets` | P | P00 | `python -m tools.gate.gates.secrets` |
| `security` | P | P00 | `python -m tools.gate.gates.security` |
| `selftest` | P | P00 | `python -m tools.gate.gates.selftest` |
| `soak` | P | P28 | `python -m tools.gate.gates.soak` |
| `state` | P | P00 | `python -m tools.gate.gates.state` |
| `trace` | P | P09 | `python -m tools.gate.gates.trace` |
| `types` | QP | P00 | `mypy .` |
| `unit` | QP | P00 | `pytest -m fast -n0 -o addopts='--cov --cov-branch'` |

Count: 47. Source: `tools/gate/catalogue.toml`.
