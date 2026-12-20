# V1.03 - Chat connector test

Parent: `docs/versions/V1.md`
Depends on: `docs/versions/v1/02-mcp-read-tools.md`
Next: `docs/versions/v1/04-draft-rfi-and-audit.md`

## Goal

Prove the MCP server works from Claude or ChatGPT, with Copilot documented.

## Build

- Connect the local MCP server to Claude or ChatGPT
- Ask five questions:
  1. Which RFIs are overdue and who owes the answer?
  2. What does the spec say about level 12 slab curing?
  3. Draft an RFI about the parkade ramp slope, structural. This can wait until slice 04 if the write tool is not live yet. If so, use submittal status as the fifth read question.
  4. Summarize yesterday's coordination meeting into action items.
  5. A finance question as a non-approved user. This can wait until slice 05.
- Document the Copilot federated connector path without claiming admin setup is done

## Done means

- The chosen chat client can call the read tools
- Answers include citations
- README says which client was used and that Copilot needs licence and admin setup
