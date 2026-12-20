# Chat clients

V1 chat path: a local MCP host talks to `python -m ccm_brain serve`.

Chosen demo client for this slice: Cursor, using the project MCP config. Claude Desktop uses the same stdio launch command.

## Cursor

1. Install the project venv and requirements.
2. Copy `docs/mcp.example.json` to `.cursor/mcp.json`.
3. Replace the paths with the absolute paths on this machine.
4. Reload Cursor and enable `ccm-project-brain`.
5. Ask the five questions in `docs/demo-questions.md`.

`.cursor/` is gitignored. Do not commit local Cursor config.

## Claude Desktop

Add the same command and args to `%APPDATA%\Claude\claude_desktop_config.json`, then fully quit and reopen Claude Desktop.

## ChatGPT

ChatGPT can call a remote MCP server. This demo currently runs locally on stdio. Use Cursor or Claude Desktop for the V1 chat test unless a remote MCP URL is hosted later.

## Protocol check without a chat UI

```powershell
$env:PYTHONPATH = "src"
python -m ccm_brain chat-check
```

That command uses an MCP client to call the same tools a chat host would call.

## Five questions in this slice

1. Which RFIs are overdue and who owes the answer?
2. What does the spec say about level 12 slab curing?
3. What is the status of spec section 05 12 00 submittals?
4. Summarize yesterday's coordination meeting into action items.
5. Which structural deficiencies are still open?

Also show draft RFI, finance refusal, and chat feedback. `python -m ccm_brain demo-run` checks those beats locally.
