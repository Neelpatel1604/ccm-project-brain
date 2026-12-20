"""Graph connector settings from environment and local .env."""

from __future__ import annotations

import os
from pathlib import Path

from ccm_brain import config

GRAPH_ROOT = "https://graph.microsoft.com/v1.0"
DEFAULT_FOLDER = "CCM-Project-Brain/pier-12-tower"
DEFAULT_REDIRECT = "http://127.0.0.1:8000/auth/microsoft/callback"
GRAPH_HONESTY = "Synthetic Pier 12 files on Microsoft Graph. No CCM data accessed."


def load_local_env() -> None:
    path = config.ROOT / ".env"
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def connector_mode() -> str:
    load_local_env()
    mode = os.environ.get("CCM_CONNECTOR", "local").strip().lower()
    return mode or "local"


def graph_enabled() -> bool:
    return connector_mode() == "graph"


def client_id() -> str:
    load_local_env()
    return os.environ.get("AZURE_CLIENT_ID", "").strip()


def tenant_id() -> str:
    load_local_env()
    return os.environ.get("AZURE_TENANT_ID", "common").strip() or "common"


def drive_kind() -> str:
    load_local_env()
    kind = os.environ.get("CCM_GRAPH_DRIVE", "onedrive").strip().lower()
    return kind if kind in {"onedrive", "sharepoint"} else "onedrive"


def folder() -> str:
    load_local_env()
    value = os.environ.get("CCM_GRAPH_FOLDER", DEFAULT_FOLDER).strip().strip("/")
    return value or DEFAULT_FOLDER


def site() -> str:
    load_local_env()
    return os.environ.get("CCM_GRAPH_SITE", "").strip()


def redirect_uri() -> str:
    load_local_env()
    return os.environ.get("CCM_GRAPH_REDIRECT", DEFAULT_REDIRECT).strip() or DEFAULT_REDIRECT


def cache_path() -> Path:
    return config.RUNTIME_DIR / "msal_cache.json"


def flow_path() -> Path:
    return config.RUNTIME_DIR / "msal_flow.json"


def scopes() -> list[str]:
    items = ["User.Read", "Files.ReadWrite"]
    if drive_kind() == "sharepoint":
        items.extend(["Sites.Read.All", "Files.ReadWrite.All"])
    return items


def honesty_text() -> str:
    if graph_enabled():
        return GRAPH_HONESTY
    return config.HONESTY
