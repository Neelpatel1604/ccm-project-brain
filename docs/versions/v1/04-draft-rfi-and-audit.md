# V1.04 - draft_rfi approval flow and audit log

Parent: `docs/versions/V1.md`
Depends on: `docs/versions/v1/03-chat-connector-test.md`
Next: `docs/versions/v1/05-finance-refusal.md`

## Goal

Show a write that stops for a human, and a log of every tool call.

## Build

- `draft_rfi` creates a draft only
- Human review step: approve, edit, or reject
- Nothing is submitted to a live system
- Audit log: who asked, which tool, what data returned, timestamp
- Simple audit log view

## Done means

- "Draft an RFI about the parkade ramp slope, structural" creates a draft
- The approval step is visible
- The draft and the chat question both appear in the audit log
