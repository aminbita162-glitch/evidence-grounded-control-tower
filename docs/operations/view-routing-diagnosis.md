# View routing diagnosis — Observatory navigation and dashboard

Status: Candidate. All pages described here serve SYNTHETIC demonstration
data only.

## Finding

The Observatory page is served by the live application at `/observatory`.
Its layout renders the fixed navigation bar with nine links: Board,
Human Gate, Workload, Passport, Memory, Simulation, Autonomy,
Capabilities and API Docs. On the live application none of the nine
target paths resolves: the handlers exist only in the separate view
application factory (`views/app.py`), which the live service does not
create. The operational dashboard view (`views/dashboard.py`) exists and
is tested, but no route serves it anywhere.

## Per-link diagnosis

| Link | Path | View module | Routed on live app | Action |
|---|---|---|---|---|
| Board | `/` | `views/pages/board.py` | No | Register the existing view |
| Human Gate | `/gate` | `views/pages/gate.py` | No | Register the existing view |
| Workload | `/workload` | `views/pages/workload.py` | No | Register the existing view |
| Passport | `/passport` | `views/pages/passport.py` | No | Register the existing view |
| Memory | `/memory` | `views/pages/memory.py` | No | Register the existing view |
| Simulation | `/simulation` | `views/pages/simulation.py` | No | Register the existing view |
| Autonomy | `/autonomy` | `views/pages/autonomy.py` | No | Register the existing view |
| Capabilities | `/capabilities` | `views/pages/capability.py` | No | Register the existing view |
| API Docs | `/api-docs` | `views/apidocs.py` | No | Register the existing view |
| Dashboard | `/dashboard` | `views/dashboard.py` | No | Register the existing view at `/dashboard` |

Every target therefore already has a view; none needs a placeholder
page. The minimal registration is a single public route module mounted
by the live application factory that renders each existing view through
the shared page layout with the Candidate title and the SYNTHETIC
banner. The dashboard route builds a fixed SYNTHETIC payload (agent
status entries, resilience index, budget envelope and Evidence summary,
each with a current `as_of` stamp) and renders it with
`views/dashboard.render_dashboard`.

## Constraints

* No kernel, decision or evidence logic is touched; the routes import
  only view modules and the application factory.
* Every page keeps the Candidate label and the SYNTHETIC data-origin
  stamp; no runtime case, ledger or tenant data reaches any page.
* Each new route is published in the OpenAPI document with an
  operationId and a summary, matching the published-contract checks.
