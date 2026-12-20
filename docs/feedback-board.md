# Feedback board

Staff can submit feedback on the page or from chat. Both write to the same board.

Statuses: new, triaged, in progress, shipped.

Seeded rows come from `data/feedback/seed.json`.

## Try it

```powershell
$env:PYTHONPATH = "src"
python -m ccm_brain api
python -m ccm_brain call submit_feedback --tool-name get_open_rfis --rating 5 --comment "Cited overdue RFIs clearly."
```

Open `http://127.0.0.1:8000/feedback`.
