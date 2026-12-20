# Auth stub

This demo does not connect to a CCM tenant. A personal or developer Microsoft account can sign in for OneDrive or SharePoint.

## Production path

1. User signs in with Entra ID.
2. MCP server uses delegated Microsoft Graph permissions.
3. The AI sees only files that person can already open.
4. No app-only god-mode access.

## Demo path

- Set `CCM_DEMO_USER` to a synthetic user id from `data/demo-users.json`.
- Default user is `maya.chen`.
- `jordan.hale` cannot open SharePoint or Procore, so project read tools refuse.
- No tokens, secrets, or live SSO in local mode.

## Graph demo path

- Set `AZURE_CLIENT_ID` and `CCM_CONNECTOR=graph`.
- Sign in with `python -m ccm_brain graph-login` or Connect Microsoft on the overview page.
- Upload synthetic Pier 12 files with `python -m ccm_brain graph-seed`.
- Tokens stay in `data/runtime/`.

See `docs/graph-connector.md`.
