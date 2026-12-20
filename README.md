# CCM Project Brain

Proposal and demo project for Clark Construction Management (CCM), AI Developer Student Co-op.

Status: V1 slice 07 measurement dashboard is on branch `v1/07-measurement-dashboard`. Power Platform design is next.

Synthetic data only. No CCM data accessed. This repository is a private working copy for the proposal. Work created on the actual placement belongs to CCM and is not posted publicly.

## Documents

- [Detailed PRD](docs/PRD.md) - full product, no delivery timeline
- [Job description](docs/JD.md) - posting text used for the proposal
- [Product horizon](docs/PRD-horizon.md) - extra ideas not yet pulled into a version
- [Build versions](docs/versions/README.md) - V1 through V9, plus small V1 slices
- [Auth stub](docs/auth-stub.md) - Entra SSO delegated flow, demo user switch
- [Chat clients](docs/chat-clients.md) - Cursor, Claude Desktop, ChatGPT
- [Copilot path](docs/copilot-path.md) - documented, admin setup not done
- [Demo questions](docs/demo-questions.md)
- [Draft RFI and audit](docs/draft-rfi.md)
- [Finance refusal](docs/finance-refusal.md)
- [Feedback board](docs/feedback-board.md)
- [Measurement dashboard](docs/measurement.md)

## Synthetic data

Pier 12 Tower lives in `data/`. See `data/README.md`. Demo clock is 2026-12-19.

Finance tables in `data/projects/pier-12-tower/finance/` are synthetic and restricted. `get_job_cost_summary` refuses non-approved users and does not return raw rows.

## Run locally

```bash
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
python -m ccm_brain call submit_feedback --tool-name get_open_rfis --rating 5 --comment "Cited overdue RFIs clearly."
python -m ccm_brain measure
```

Draft review: `http://127.0.0.1:8000/drafts`. Audit log: `http://127.0.0.1:8000/audit`. Feedback board: `http://127.0.0.1:8000/feedback`. Measurement: `http://127.0.0.1:8000/measurement`.

Uses per tool come from the audit log. Ratings come from feedback. Time saved is an estimate against a stated manual baseline and is labeled as synthetic demo numbers.

MCP stdio is `python -m ccm_brain serve`. FastAPI health and tool wrappers are at `http://127.0.0.1:8000`.

Default demo user is `maya.chen`. Set `CCM_DEMO_USER=jordan.hale` to see the permission wall on project reads.

## Chat

V1 chat client for this demo: Cursor MCP, with Claude Desktop using the same stdio server. See `docs/chat-clients.md` and `docs/mcp.example.json`.

Copilot federated connectors need a Copilot licence and tenant admin setup. That path is documented in `docs/copilot-path.md` and is not configured in this repo.

## Next

Build V1 from `docs/versions/v1/`, one slice at a time. Do not start V2 until V1 is done.
