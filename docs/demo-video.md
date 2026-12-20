# Two-minute demo video

Record this yourself. This repo does not include a recorded video file.

Use Cursor or Claude with the MCP server, or screen-record `python -m ccm_brain demo-run`.

Synthetic data only. No CCM data accessed.

## Script

**0:00** Ask: Which RFIs are overdue and who owes the answer?

Show RFI-014 and RFI-018, ball-in-court owners, and the Procore citation.

**0:20** Ask: What does the spec say about level 12 slab curing?

Show the excerpt and the SharePoint spec citation.

**0:40** Ask: Draft an RFI about the parkade ramp slope, structural.

Show the local draft. Open `/drafts` and approve, edit, or reject. Nothing goes to a live system.

**1:00** Ask: Summarize yesterday's coordination meeting into action items.

Show owners and due dates from the 2026-12-18 transcript.

**1:20** Ask a finance question as a non-approved user.

Show the refusal. No job cost rows.

**1:40** Submit feedback from chat. Open `/feedback`, then `/measurement`.

Show the new board row, uses, ratings, and the synthetic time-saved label.

**2:00** Stop. Say synthetic data only.

## CLI stand-in

```powershell
$env:PYTHONPATH = "src"
python -m ccm_brain api
python -m ccm_brain demo-run
```

`demo-run` prints the same six beats with citations, the draft, the finance refusal, and the board plus measurement snapshot.
