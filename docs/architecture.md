# Architecture

Synthetic demo. No CCM tenant is connected.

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

## Path

1. Chat host calls `python -m ccm_brain serve` over MCP stdio.
2. Tools call connector classes. Those classes return simulated Graph or Procore-shaped responses over local files.
3. FastAPI wraps the same tools and serves drafts, audit, feedback, measurement, and the daily report mock.
4. Every tool call is audit-logged.

## SharePoint Graph path

Production path, not connected here:

1. The user signs in with Entra ID.
2. The MCP server calls Microsoft Graph with delegated permissions.
3. The AI sees only files that person can already open.
4. No app-only god-mode access.

Demo path:

- Local SharePoint-like folders under `data/projects/pier-12-tower/sharepoint/`
- Simulated Graph responses from `SharePointConnector`
- Demo identity from `CCM_DEMO_USER`

See `docs/auth-stub.md`.

## Source of truth

- RFIs and submittals: Procore
- Specs, drawings, deficiencies, meetings: SharePoint

## Not in this demo

- Live SharePoint, Procore, Sage, Jonas, or Copilot admin setup
- A shipped Power Apps app
- Blender MCP. That tool already exists elsewhere. This repo does not build it or connect it in V1.
