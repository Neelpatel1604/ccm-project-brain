# V1.02 - MCP server skeleton and read tools

Parent: `docs/versions/V1.md`
Depends on: `docs/versions/v1/01-dataset.md`
Next: `docs/versions/v1/03-chat-connector-test.md`

## Goal

A local MCP server that can answer the read questions from the synthetic project.

## Build

- MCP server skeleton
- Connector interfaces for SharePoint-like files and Procore-style records
- Simulated Graph and Procore responses over local data
- Tools:
  - `search_project_documents`
  - `get_open_rfis`
  - `get_submittal_status`
  - `get_deficiencies`
  - `summarize_meeting`
- Every tool returns a cited source
- Not found beats guessing
- Auth stub documented as Entra SSO delegated flow

## Done means

- Server starts locally
- Each read tool returns cited synthetic data
- Connector code is separated from tool code so a later real API can replace the stub
