# Microsoft Graph connector

This path reads synthetic Pier 12 Tower files from the signed-in user's OneDrive or SharePoint drive. It does not connect to a CCM tenant.

Default remains local folders. Set `CCM_CONNECTOR=graph` only after Microsoft sign-in is configured.

## What is live

- Delegated Microsoft Graph sign-in
- OneDrive reads and uploads for `/me/drive`
- SharePoint site drive reads when `CCM_GRAPH_DRIVE=sharepoint` and `CCM_GRAPH_SITE` is set
- Search, deficiencies, and meeting summary from the uploaded Pier 12 files

## What stays local

- Procore RFIs and submittals
- Finance refusal
- Draft RFI review
- Feedback and measurement

## Setup

1. Register a public client app in Entra ID.
2. Add redirect URI `http://127.0.0.1:8000/auth/microsoft/callback`.
3. Allow public client flows.
4. Add delegated permissions: `User.Read`, `Files.ReadWrite`. For SharePoint also add `Sites.Read.All` and `Files.ReadWrite.All`.
5. Copy `.env.example` to `.env` and set `AZURE_CLIENT_ID`.
6. Install requirements, then sign in.

```powershell
pip install -r requirements.txt
$env:PYTHONPATH = "src"
$env:CCM_CONNECTOR = "graph"
python -m ccm_brain graph-login
python -m ccm_brain graph-seed
python -m ccm_brain call search_project_documents --query "level 12 slab curing" --doc-type spec
python -m ccm_brain api
```

Open `http://127.0.0.1:8000` and use Connect Microsoft if you prefer the browser sign-in.

## Honesty

- Files uploaded by `graph-seed` are the same synthetic Pier 12 documents already in this repo.
- No CCM data is accessed.
- Tokens stay in `data/runtime/`, which is gitignored.
- A personal Microsoft account can use OneDrive. SharePoint site drives need a Microsoft 365 work or school tenant.
