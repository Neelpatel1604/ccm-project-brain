# Governance

These rules are demo controls over synthetic data. They are the same shape a CCM placement would need. They are not a live CCM policy.

## Identity and access

- Production path: Entra SSO and delegated Microsoft Graph. The AI sees only what the signed-in person can open.
- Local demo path: `CCM_DEMO_USER`. Default `maya.chen`. `jordan.hale` cannot open SharePoint or Procore.
- Graph demo path: the signed-in Microsoft user can open only that account's OneDrive or SharePoint files.
- No god-mode app access.

## Restricted data

- Sage and Jonas style finance ships disabled.
- `get_job_cost_summary` refuses non-approved users.
- The refusal must not include job cost, invoice, or payroll-like rows.

## Writes

- `draft_rfi` creates a local draft. A human approves, edits, or rejects.
- Nothing is submitted to Procore, SharePoint, or a CCM tenant.
- `submit_feedback` writes to the local board only.

## Allowlisted tools

- Chat hosts should call the tools this server exposes.
- `trigger_flow` runs only `rfi_sla_reminder`. Other flow names are refused.
- The SLA stub drafts reminders. It does not send mail.

## Audit

Every tool call records who asked, which tool, what came back, and the timestamp.

Open `http://127.0.0.1:8000/audit` while the API is running.

## Honesty

- Synthetic data only. No CCM data accessed.
- Copilot admin setup is documented and not done.
- Blender MCP is not built in this repo.
