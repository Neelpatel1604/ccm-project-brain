"""Connector status for CLI and the overview page."""

from __future__ import annotations

from typing import Any

from ccm_brain.graph.auth import acquire_token, signed_in_account
from ccm_brain.graph.settings import (
    client_id,
    connector_mode,
    drive_kind,
    folder,
    graph_enabled,
    honesty_text,
    site,
)


def graph_status() -> dict[str, Any]:
    account = signed_in_account()
    token = acquire_token() if account else None
    return {
        "connector": connector_mode(),
        "graph_enabled": graph_enabled(),
        "client_id_set": bool(client_id()),
        "drive": drive_kind(),
        "folder": folder(),
        "site": site() or None,
        "signed_in": bool(token),
        "account": account,
        "honesty": honesty_text(),
    }
