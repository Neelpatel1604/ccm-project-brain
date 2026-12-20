"""Delegated Microsoft Graph login with MSAL public client and PKCE."""

from __future__ import annotations

import json
from typing import Any

from ccm_brain import config
from ccm_brain.graph.settings import (
    cache_path,
    client_id,
    flow_path,
    redirect_uri,
    scopes,
    tenant_id,
)


class GraphAuthError(Exception):
    pass


def _msal():
    try:
        import msal
    except ImportError as exc:
        raise GraphAuthError("Install msal to sign in to Microsoft Graph.") from exc
    return msal


def _ensure_runtime() -> None:
    config.RUNTIME_DIR.mkdir(parents=True, exist_ok=True)


def _load_cache():
    msal = _msal()
    cache = msal.SerializableTokenCache()
    path = cache_path()
    if path.is_file():
        cache.deserialize(path.read_text(encoding="utf-8"))
    return cache


def _save_cache(cache) -> None:
    if not cache.has_state_changed:
        return
    _ensure_runtime()
    cache_path().write_text(cache.serialize(), encoding="utf-8")


def _app():
    app_id = client_id()
    if not app_id:
        raise GraphAuthError("Set AZURE_CLIENT_ID before Microsoft Graph sign-in.")
    msal = _msal()
    cache = _load_cache()
    app = msal.PublicClientApplication(
        app_id,
        authority=f"https://login.microsoftonline.com/{tenant_id()}",
        token_cache=cache,
    )
    return app, cache


def signed_in_account() -> dict[str, Any] | None:
    if not client_id():
        return None
    try:
        app, cache = _app()
    except GraphAuthError:
        return None
    accounts = app.get_accounts()
    _save_cache(cache)
    if not accounts:
        return None
    account = accounts[0]
    return {
        "username": account.get("username"),
        "name": account.get("name") or account.get("username"),
        "home_account_id": account.get("home_account_id"),
    }


def acquire_token() -> str | None:
    if not client_id():
        return None
    try:
        app, cache = _app()
    except GraphAuthError:
        return None
    accounts = app.get_accounts()
    if not accounts:
        _save_cache(cache)
        return None
    result = app.acquire_token_silent(scopes(), account=accounts[0])
    _save_cache(cache)
    if result and result.get("access_token"):
        return result["access_token"]
    return None


def start_auth_flow() -> str:
    app, cache = _app()
    flow = app.initiate_auth_code_flow(scopes(), redirect_uri=redirect_uri())
    _ensure_runtime()
    flow_path().write_text(json.dumps(flow), encoding="utf-8")
    _save_cache(cache)
    auth_uri = flow.get("auth_uri")
    if not auth_uri:
        raise GraphAuthError("Microsoft Graph sign-in could not start.")
    return auth_uri


def finish_auth_flow(query: dict[str, str]) -> dict[str, Any]:
    path = flow_path()
    if not path.is_file():
        raise GraphAuthError("Microsoft Graph sign-in was not started.")
    flow = json.loads(path.read_text(encoding="utf-8"))
    app, cache = _app()
    result = app.acquire_token_by_auth_code_flow(flow, query)
    _save_cache(cache)
    path.unlink(missing_ok=True)
    if not result or "access_token" not in result:
        detail = (result or {}).get("error_description") or "Microsoft Graph sign-in failed."
        raise GraphAuthError(detail)
    return result


def device_login() -> dict[str, Any]:
    app, cache = _app()
    flow = app.initiate_device_flow(scopes=scopes())
    if "user_code" not in flow:
        raise GraphAuthError(flow.get("error_description") or "Device login could not start.")
    print(flow["message"])
    result = app.acquire_token_by_device_flow(flow)
    _save_cache(cache)
    if not result or "access_token" not in result:
        detail = (result or {}).get("error_description") or "Microsoft Graph sign-in failed."
        raise GraphAuthError(detail)
    return result


def logout() -> None:
    if cache_path().is_file():
        cache_path().unlink()
    if flow_path().is_file():
        flow_path().unlink()
