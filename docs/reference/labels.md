# Label Legend

Generated from `schemas/labels.json`. Never edit this file.

Every datum in the system carries a provenance label (Part 3 §3.8).

| Label | Strength rank | ALLOW-eligible | Meaning |
|---|---|---|---|
| `OFFICIAL` | 6 | Yes | Taken from an official source with a recorded licence. |
| `DERIVED` | 5 | Yes | Computed from OFFICIAL data under a declared rule. |
| `SECONDARY` | 4 | No | From a secondary or unverified official source. |
| `SIMULATED_RULE` | 3 | No | Result of a simulation overlay; never an ALLOW basis. |
| `SYNTHETIC` | 3 | No | Generated for testing or demonstration; never real data. |
| `ASSUMPTION` | 2 | No | Design parameter, not yet measured or confirmed. |
| `UNVERIFIED` | 1 | No | Not yet verified against an official source. |

Weakest-of rule: A derived datum takes the weakest label of its inputs (minimum rank). When ranks are equal, any of the tied labels may be returned; the implementation must be consistent.

Source: `schemas/labels.json`.
