# CCM Project Brain

A local project brain for construction Q&A. A chat host asks a question, an MCP server calls a tool, and the answer comes back with a cited source file.

This repository is a proposal demo for the Clark Construction Management (CCM) AI Developer Student Co-op. It uses a synthetic tower job, Pier 12 Tower. No CCM data accessed.

The demo is built to show the work in the posting: connect AI to project documents, use MCP, keep writes behind human review, collect feedback, and measure tool use.

## Architecture

```mermaid
flowchart TD
  user[User in Cursor or Claude]
  mcpClient[MCP client]
  server[CCM Project Brain MCP server]
  api[FastAPI pages]
  sharepoint[SharePoint connector]
  procore[Procore connector]
  finance[Finance connector]
  flows[Allowlisted flow stub]
  data[Synthetic Pier 12 Tower files]
  audit[Audit log]
  board[Feedback board]
  measure[Measurement dashboard]

  user --> mcpClient --> server
  user --> api
  server --> sharepoint
  server --> procore
  server --> finance
  server --> flows
  api --> server
  sharepoint --> data
  procore --> data
  finance --> data
  server --> audit
  api --> board
  api --> measure
  audit --> measure
  board --> measure
```

1. The chat host starts `python -m ccm_brain serve` over MCP stdio.
2. Tools call connector classes. Local mode reads the synthetic files. Graph mode reads the same files from OneDrive or SharePoint with a delegated user token.
3. FastAPI wraps the same tools and serves drafts, audit, feedback, measurement, and the daily report mock.
4. Every tool call is audit-logged.

Source of truth: RFIs and submittals come from Procore-style records. Specs, drawings, deficiencies, and meetings come from SharePoint-like files.

More connector notes: [docs/architecture.md](docs/architecture.md). Access rules: [docs/governance.md](docs/governance.md).

## Replicate the demo

You need Python 3.11 or newer.

### 1. Install

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
$env:PYTHONPATH = "src"
```

On macOS or Linux, activate with `source .venv/bin/activate` and set `PYTHONPATH=src`.

### 2. Start the web app

```powershell
python -m ccm_brain api
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000).

| Page | URL |
| --- | --- |
| Overview | `/` |
| RFI drafts | `/drafts` |
| Feedback | `/feedback` |
| Measurement | `/measurement` |
| Audit log | `/audit` |
| Daily report mock | `/power-apps/daily-report` |

### 3. Load MCP in Cursor

1. Copy [docs/mcp.example.json](docs/mcp.example.json) to `.cursor/mcp.json`.
2. Replace the Python path, `PYTHONPATH`, and project paths with the absolute paths on your machine.
3. Reload Cursor, open MCP settings, and enable `ccm-project-brain`.
4. Confirm the server is listed and the tools appear, including `search_project_documents` and `get_open_rfis`.

Example config:

```json
{
  "mcpServers": {
    "ccm-project-brain": {
      "command": "C:\\path\\to\\ccm-project-brain\\.venv\\Scripts\\python.exe",
      "args": ["-m", "ccm_brain", "serve"],
      "env": {
        "PYTHONPATH": "C:\\path\\to\\ccm-project-brain\\src",
        "CCM_DEMO_USER": "maya.chen"
      }
    }
  }
}
```

To read the synthetic files from OneDrive, add `"CCM_CONNECTOR": "graph"` to that `env` block after Graph sign-in.

Claude Desktop can use the same stdio command. MCP Inspector can load the same server to call one tool at a time. Details: [docs/chat-clients.md](docs/chat-clients.md).

## What it does

A person can ask project questions in Cursor or Claude, or open the local web pages.

| Capability | How it shows up |
| --- | --- |
| Document search | Specs, contracts, permits, and drawings, with a source path |
| Project records | Open RFIs, submittal status, deficiencies, meeting actions |
| Human review | Draft RFI only. A person approves, edits, or rejects it |
| Governance | Finance stays closed unless the demo user is approved |
| Feedback and measurement | Chat and page feedback land on one board. Tool uses come from the audit log |

Default data path is the local synthetic folders. An optional Microsoft Graph path can read the same Pier 12 files from the signed-in user's OneDrive or SharePoint.

Then ask:

1. What does the spec say about level 12 slab curing?
2. Which RFIs are overdue and who owes the answer?

More questions: [docs/demo-questions.md](docs/demo-questions.md).

Search in chat uses natural language. The tool itself matches keywords in the files, then returns the matching text and the source path.

## Optional: read the same files from OneDrive

Local folders are enough to replicate the demo. To use Microsoft Graph:

1. Register a public client app in Entra ID.
2. Copy `.env.example` to `.env`, set `AZURE_CLIENT_ID`, and set `CCM_CONNECTOR=graph`.
3. Sign in, upload the synthetic Pier 12 files, then start the app again.

Full Graph steps: [docs/graph-connector.md](docs/graph-connector.md).

A personal Microsoft account can use OneDrive. SharePoint site drives need a Microsoft 365 work or school tenant.

## Demo users

Default user is `maya.chen`. Set `CCM_DEMO_USER=jordan.hale` to see the permission wall on project reads. Finance summary stays available only for an approved user.

## Data

Pier 12 Tower lives in `data/`. Demo clock is 2026-12-19. See [data/README.md](data/README.md).

## Documents

- [Architecture](docs/architecture.md)
- [Governance](docs/governance.md)
- [Microsoft Graph connector](docs/graph-connector.md)
- [Chat clients](docs/chat-clients.md)
- [Demo questions](docs/demo-questions.md)
- [Draft RFI and audit](docs/draft-rfi.md)
- [Feedback board](docs/feedback-board.md)
- [Measurement dashboard](docs/measurement.md)
- [Detailed PRD](docs/PRD.md)
- [Job description](docs/JD.md)
- [Pilot plan](docs/pilot-plan.md)
- [Pilot proposal](docs/pilot-proposal.md)

## Notes

- Synthetic Pier 12 Tower data only. No CCM data accessed.
- Microsoft Graph, when enabled, reads those synthetic files from the signed-in user's OneDrive or SharePoint.
- Finance is restricted.
- The daily report page is a design mock for Power Apps.
- Copilot tenant setup is documented in [docs/copilot-path.md](docs/copilot-path.md) and is not configured here.
- Blender MCP is a separate tool. This repo does not build it.
