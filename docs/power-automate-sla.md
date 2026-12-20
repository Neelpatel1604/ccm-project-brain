# Power Automate flow design: RFI 48-hour SLA reminder

V1 design only. The MCP tool `trigger_flow` is a stub. No live Power Automate tenant is connected.

## Trigger

- Recurrence: every morning
- Or MCP call: `trigger_flow` with `flow_name=rfi_sla_reminder`

## Steps

1. Read open RFIs from the source of truth, Procore in this demo.
2. Keep rows where due date is within 48 hours or already overdue.
3. Draft a reminder to the ball-in-court owner.
4. Stop for a human. The flow does not send mail by itself in V1.
5. Write the run to the audit log.

## Allowlist

Only `rfi_sla_reminder` is allowed. Any other flow name is refused.

## Demo

```powershell
python -m ccm_brain call trigger_flow --flow-name rfi_sla_reminder
python -m ccm_brain call trigger_flow --flow-name unknown_flow
```
