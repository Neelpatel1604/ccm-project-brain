# Draft RFI and audit

`draft_rfi` creates a local draft only.

Human review:

- Approve locally
- Edit the question
- Reject

Nothing is submitted to Procore, SharePoint, or a CCM tenant.

## Try it

```powershell
$env:PYTHONPATH = "src"
python -m ccm_brain call draft_rfi --question "What is the required parkade ramp slope, structural?" --discipline structural
python -m ccm_brain api
```

Then open:

- `http://127.0.0.1:8000/drafts`
- `http://127.0.0.1:8000/audit`

Every tool call writes who asked, which tool, what came back, and the timestamp.
