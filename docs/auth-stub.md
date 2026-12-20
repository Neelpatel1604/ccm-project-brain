# Auth stub

V1 does not connect to a CCM tenant.

## Production path

1. User signs in with Entra ID.
2. MCP server uses delegated Microsoft Graph permissions.
3. The AI sees only files that person can already open.
4. No app-only god-mode access.

## Demo path

- Set `CCM_DEMO_USER` to a synthetic user id from `data/demo-users.json`.
- Default user is `maya.chen`.
- `jordan.hale` cannot open SharePoint or Procore, so project read tools refuse.
- No tokens, secrets, or live SSO.

This stub exists so the connector interface can later accept a real delegated token without rewriting the tools.
