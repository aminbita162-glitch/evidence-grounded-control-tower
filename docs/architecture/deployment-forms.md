# Deployment Forms

Three deployment forms use the same container image and API (Part 3 §3.32).

| Form | Description |
|---|---|
| Hosted web service | One container image on the hosting platform with a managed database. Single entry point. |
| Organisation deployment | The same image on-premises or in a private cloud through a container bundle (application, database, policy engine) configured only by environment and secret files. No dependency on the hosting platform. |
| Local single-user mode | The same bundle on one machine. A native desktop shell may wrap it later through the extension seam (3.19). No desktop application is part of the committed scope. |

Every form uses:
- the same API under `/api/v1`,
- the same tenant model and isolation controls,
- the same gate set and evidence ledger,
- the same pack and policy activation mechanism.

Deployment is an owner action. The agent deploys nothing and proposes no
deployment without an explicit owner decision.
