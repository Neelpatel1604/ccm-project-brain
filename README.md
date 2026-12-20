# CCM Project Brain

Proposal and demo project for Clark Construction Management (CCM), AI Developer Student Co-op.

Status: V1 slice 09 demo pack is on branch `v1/09-demo-pack`. V1 is not marked done until this slice is merged.

Synthetic data only. No CCM data accessed. This repository is a private working copy for the proposal. Work created on the actual placement belongs to CCM and is not posted publicly.

## Documents

- [Detailed PRD](docs/PRD.md) - full product, no delivery timeline
- [Job description](docs/JD.md) - posting text used for the proposal
- [Product horizon](docs/PRD-horizon.md) - extra ideas not yet pulled into a version
- [Build versions](docs/versions/README.md) - V1 through V9, plus small V1 slices
- [Architecture](docs/architecture.md) - diagram, connectors, SharePoint Graph path
- [Governance](docs/governance.md) - access, finance wall, writes, audit, honesty
- [Auth stub](docs/auth-stub.md) - Entra SSO delegated flow, demo user switch
- [Microsoft Graph connector](docs/graph-connector.md) - OneDrive and SharePoint demo path
- [Chat clients](docs/chat-clients.md) - Cursor, Claude Desktop, ChatGPT
- [Copilot path](docs/copilot-path.md) - documented, admin setup not done
- [Demo questions](docs/demo-questions.md)
- [Draft RFI and audit](docs/draft-rfi.md)
- [Finance refusal](docs/finance-refusal.md)
- [Feedback board](docs/feedback-board.md)
- [Measurement dashboard](docs/measurement.md)
- [Power Automate SLA flow](docs/power-automate-sla.md)
- [Power Apps daily report form](docs/power-apps-daily-report.md)
- [Pilot plan](docs/pilot-plan.md)
- [Pilot proposal](docs/pilot-proposal.md)

## Synthetic data

Pier 12 Tower lives in `data/`. See `data/README.md`. Demo clock is 2026-12-19.

Finance tables in `data/projects/pier-12-tower/finance/` are synthetic and restricted. `get_job_cost_summary` refuses non-approved users and does not return raw rows.

## Architecture

```mermaid
flowchart TD
  user[User in Cursor or Claude]
  mcp[CCM Project Brain MCP server]
  tools[Cited tools]
  files[Synthetic Pier 12 Tower files]
  pages[FastAPI pages]

  user --> mcp --> tools --> files
  user --> pages --> tools
```

Chat hosts call the local MCP server. Tools read synthetic SharePoint or Procore files through connector classes. FastAPI serves drafts, audit, feedback, measurement, and the daily report mock. Details: `docs/architecture.md`.

## SharePoint Graph path

Production path: the user signs in with Entra ID, the MCP server calls Microsoft Graph with delegated permissions, and the AI sees only files that person can already open. No app-only god-mode access.

Demo path: local SharePoint-like folders, simulated Graph responses, and `CCM_DEMO_USER`. See `docs/auth-stub.md` and `docs/governance.md`.

Optional live path: set `CCM_CONNECTOR=graph`, sign in with Microsoft, and read the same synthetic Pier 12 files from OneDrive or SharePoint. See `docs/graph-connector.md`. This still uses synthetic data. No CCM tenant is connected.

## Run locally

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
$env:PYTHONPATH = "src"
python -m ccm_brain call get_open_rfis --overdue-only
python -m ccm_brain chat-check
python -m ccm_brain serve
python -m ccm_brain call draft_rfi --question "What is the required parkade ramp slope, structural?" --discipline structural
python -m ccm_brain api
$env:CCM_DEMO_USER = "jordan.hale"
python -m ccm_brain call get_job_cost_summary
$env:CCM_DEMO_USER = "maya.chen"
python -m ccm_brain call submit_feedback --tool-name get_open_rfis --rating 5 --comment "Cited overdue RFIs clearly."
python -m ccm_brain measure
python -m ccm_brain call trigger_flow --flow-name rfi_sla_reminder
python -m ccm_brain demo-run
```

Draft review: `http://127.0.0.1:8000/drafts`. Audit log: `http://127.0.0.1:8000/audit`. Feedback board: `http://127.0.0.1:8000/feedback`. Measurement: `http://127.0.0.1:8000/measurement`. Daily report mock: `http://127.0.0.1:8000/power-apps/daily-report`.

Uses per tool come from the audit log. Ratings come from feedback. Time saved is an estimate against a stated manual baseline and is labeled as synthetic demo numbers.

MCP stdio is `python -m ccm_brain serve`. FastAPI health and tool wrappers are at `http://127.0.0.1:8000`.

Default demo user is `maya.chen`. Set `CCM_DEMO_USER=jordan.hale` to see the permission wall on project reads.

## Power Platform design

V1 includes a Power Automate flow design for the RFI 48-hour SLA reminder, plus a trigger stub that refuses unknown flow names. See `docs/power-automate-sla.md`.

V1 also includes a Power Apps daily report form design and an HTML mock at `http://127.0.0.1:8000/power-apps/daily-report`. See `docs/power-apps-daily-report.md`. This is not a shipped Power Apps app.

## Chat

V1 chat client for this demo: Cursor MCP, with Claude Desktop using the same stdio server. See `docs/chat-clients.md` and `docs/mcp.example.json`.

Copilot federated connectors need a Copilot licence and tenant admin setup. That path is documented in `docs/copilot-path.md` and is not configured in this repo.

## Honesty

- Synthetic Pier 12 Tower data only. No CCM tenant files.
- Microsoft Graph, when enabled, reads those synthetic files from the signed-in user's OneDrive or SharePoint.
- Finance is restricted and refused for non-approved users.
- Copilot admin setup is not done.
- The daily report page is a mock, not a shipped Power Apps app.
- Blender MCP already exists as a separate tool. This repo does not build it and does not connect it in V1.

## Next

Merge slice 09 after the demo pack is checked. Do not start V2 until V1 is done.
