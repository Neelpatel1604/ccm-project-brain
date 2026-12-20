"""Minimal Microsoft Graph HTTP client."""

from __future__ import annotations

import json
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from ccm_brain.graph.auth import GraphAuthError, acquire_token
from ccm_brain.graph.settings import GRAPH_ROOT, drive_kind, site


class GraphClientError(Exception):
    def __init__(self, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status


class GraphClient:
    def __init__(self, token_provider: Callable[[], str | None] | None = None) -> None:
        self.token_provider = token_provider or acquire_token

    def get_json(self, path: str) -> dict[str, Any]:
        payload = self._request("GET", path)
        return json.loads(payload.decode("utf-8") or "{}")

    def get_text(self, path: str) -> str:
        return self._request("GET", path).decode("utf-8")

    def put_bytes(self, path: str, content: bytes, content_type: str) -> dict[str, Any]:
        payload = self._request("PUT", path, content, content_type)
        if not payload:
            return {}
        return json.loads(payload.decode("utf-8"))

    def post_json(self, path: str, body: dict[str, Any]) -> dict[str, Any]:
        payload = self._request(
            "POST",
            path,
            json.dumps(body).encode("utf-8"),
            "application/json",
        )
        if not payload:
            return {}
        return json.loads(payload.decode("utf-8"))

    def me(self) -> dict[str, Any]:
        return self.get_json("/me")

    def drive_base(self) -> str:
        if drive_kind() == "sharepoint":
            site_ref = site()
            if not site_ref:
                raise GraphClientError("Set CCM_GRAPH_SITE to hostname:/sites/name.")
            encoded = quote(site_ref, safe=":/")
            info = self.get_json(f"/sites/{encoded}")
            site_id = info.get("id")
            if not site_id:
                raise GraphClientError("SharePoint site was not found.")
            return f"/sites/{site_id}/drive"
        return "/me/drive"

    def _request(
        self,
        method: str,
        path: str,
        body: bytes | None = None,
        content_type: str | None = None,
    ) -> bytes:
        token = self.token_provider()
        if not token:
            raise GraphAuthError("Microsoft Graph is not signed in.")
        url = path if path.startswith("http") else f"{GRAPH_ROOT}{path}"
        headers = {"Authorization": f"Bearer {token}"}
        if content_type:
            headers["Content-Type"] = content_type
        request = Request(url, data=body, headers=headers, method=method)
        try:
            with urlopen(request, timeout=30) as response:
                return response.read()
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise GraphClientError(
                f"Microsoft Graph {method} {path} failed: {exc.code} {detail[:300]}",
                status=exc.code,
            ) from exc
        except URLError as exc:
            raise GraphClientError(f"Microsoft Graph request failed: {exc.reason}") from exc
