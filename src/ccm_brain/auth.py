"""Demo auth stub for Entra SSO delegated access.

Production path: the signed-in user authenticates with Entra ID, the MCP
server calls Microsoft Graph with delegated permissions, and the AI sees
only files that person can already open.

Demo path: CCM_DEMO_USER selects a synthetic user from data/demo-users.json.
No tokens, no tenant, no god-mode app access.
"""

from __future__ import annotations

import json
import os
from contextvars import ContextVar
from typing import Any

from ccm_brain.config import DEFAULT_USER, USERS_PATH

_REQUEST_USER: ContextVar[str | None] = ContextVar("ccm_request_user", default=None)


class AccessDenied(Exception):
    def __init__(self, user_id: str, system: str) -> None:
        self.user_id = user_id
        self.system = system
        super().__init__(
            f"Access denied for {user_id} on {system}. "
            "The demo user cannot open that system."
        )


def load_users() -> list[dict[str, Any]]:
    payload = json.loads(USERS_PATH.read_text(encoding="utf-8"))
    return payload["users"]


def set_request_user(user_id: str | None) -> None:
    _REQUEST_USER.set(user_id)


def known_user(user_id: str) -> bool:
    return any(user["id"] == user_id for user in load_users())


def get_user(user_id: str | None = None) -> dict[str, Any]:
    wanted = (
        user_id
        or _REQUEST_USER.get()
        or os.environ.get("CCM_DEMO_USER", DEFAULT_USER)
    )
    for user in load_users():
        if user["id"] == wanted:
            return user
    raise AccessDenied(wanted, "identity")


def require_access(system: str, user_id: str | None = None) -> dict[str, Any]:
    user = get_user(user_id)
    if system not in user.get("can_open", []):
        raise AccessDenied(user["id"], system)
    return user
