# Finance refusal

The Sage/Jonas connector ships disabled. Finance data is synthetic and restricted.

`get_job_cost_summary` is present on purpose. For a non-approved user it refuses.

Demo users, including Maya Chen and Jordan Hale, are not finance-approved in V1.

The refusal must not include job cost, invoice, commitment, or payroll-like rows.

## Try it

```powershell
$env:PYTHONPATH = "src"
$env:CCM_DEMO_USER = "jordan.hale"
python -m ccm_brain call get_job_cost_summary
```

Expect a refusal, then check `http://127.0.0.1:8000/audit` for the logged refusal.
