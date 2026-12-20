# Measurement dashboard

One page for the demo: `http://127.0.0.1:8000/measurement`

## What is counted

- Uses per tool, from the audit log
- Unique users per tool
- Average rating from the feedback board

## What is only an estimate

Time saved uses a stated manual baseline, for example 12 minutes for a document search versus 1 minute with the tool. Those baselines are synthetic demo numbers. They are not a CCM pilot measurement.

## Try it

```powershell
$env:PYTHONPATH = "src"
python -m ccm_brain chat-check
python -m ccm_brain measure
python -m ccm_brain api
```

Then open `/measurement`. After the demo questions, uses and the time-saved estimate should move.
