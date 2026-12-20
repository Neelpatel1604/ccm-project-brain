# V1.05 - Finance refusal path

Parent: `docs/versions/V1.md`
Depends on: `docs/versions/v1/04-draft-rfi-and-audit.md`
Next: `docs/versions/v1/06-feedback-board.md`

## Goal

Make the permission wall visible. Refusal is the feature.

## Build

- Restricted Sage/Jonas connector, disabled by default
- Finance tool present
- Non-approved user asks a finance question
- Tool refuses, with reason
- No raw finance rows in the chat answer
- Refusal is audit-logged

## Done means

- A non-approved user cannot get job cost, invoice, or payroll-like data
- The refusal text is clear enough to show in the demo video
- README states this is synthetic finance data
