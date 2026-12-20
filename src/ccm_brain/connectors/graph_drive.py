"""SharePoint-shaped reads over a live OneDrive or SharePoint drive."""

from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any
from urllib.parse import quote

from ccm_brain.connectors.documents import (
    DOC_LIBRARIES,
    graph_list,
    match_meeting,
    open_deficiencies,
    search_files,
)
from ccm_brain.graph.auth import GraphAuthError
from ccm_brain.graph.client import GraphClient, GraphClientError
from ccm_brain.graph.settings import drive_kind, folder

CACHE_TTL_SECONDS = 90
_FILE_CACHE: dict[str, tuple[float, list[dict[str, Any]]]] = {}


class GraphSharePointConnector:
    def __init__(self, client: GraphClient | None = None) -> None:
        self.client = client or GraphClient()
        self._use_cache = client is None

    def graph_list(self, items: list[dict[str, Any]]) -> dict[str, Any]:
        kind = drive_kind()
        return graph_list(
            items,
            simulated=False,
            context=f"https://graph.microsoft.com/v1.0/$metadata#{kind}/drive/items",
        )

    def search_documents(
        self,
        project: str,
        query: str,
        doc_type: str | None = None,
    ) -> dict[str, Any]:
        libraries = _libraries_for(doc_type)
        files: list[dict[str, Any]] = []
        for library in libraries:
            files.extend(self._folder_files(f"{folder()}/sharepoint/{library}"))
        return self.graph_list(search_files(files, query, doc_type))

    def get_deficiencies(self, project: str, trade: str | None = None) -> dict[str, Any]:
        path = f"{folder()}/sharepoint/Lists/deficiency-log.json"
        item = self._read_file(path)
        if item is None:
            response = self.graph_list([])
            response["list"] = "deficiency-log"
            response["path"] = path
            return response
        payload = json.loads(item["text"])
        rows = open_deficiencies(payload, item["path"], trade)
        response = self.graph_list(rows)
        response["list"] = "deficiency-log"
        response["path"] = item["path"]
        return response

    def get_meeting(self, project: str, date: str) -> dict[str, Any] | None:
        files = self._folder_files(f"{folder()}/meetings")
        return match_meeting(files, date)

    def _folder_files(self, path: str) -> list[dict[str, Any]]:
        self._require_live_token()
        cached = _cache_get(path) if self._use_cache else None
        if cached is not None:
            return cached
        drive = self.client.drive_base()
        metas: list[dict[str, Any]] = []
        self._collect_file_meta(drive, path, metas)
        files = self._download_all(drive, metas)
        if self._use_cache:
            _cache_set(path, files)
        return files

    def _read_file(self, path: str) -> dict[str, Any] | None:
        self._require_live_token()
        cached = _cache_get(path) if self._use_cache else None
        if cached is not None:
            return cached[0] if cached else None
        drive = self.client.drive_base()
        encoded = quote(path, safe="/")
        try:
            meta = self.client.get_json(f"{drive}/root:/{encoded}")
        except GraphClientError as exc:
            if exc.status == 404:
                if self._use_cache:
                    _cache_set(path, [])
                return None
            raise
        if "folder" in meta:
            return None
        item = {
            "id": meta.get("id") or path,
            "name": meta.get("name") or path.rsplit("/", 1)[-1],
            "library": _library_for(path),
            "text": self._item_text(drive, meta),
            "path": path,
            "webUrl": meta.get("webUrl") or path,
        }
        if self._use_cache:
            _cache_set(path, [item])
        return item

    def _require_live_token(self) -> None:
        if not self._use_cache:
            return
        from ccm_brain.graph.auth import acquire_token

        if not acquire_token():
            raise GraphAuthError("Microsoft Graph is not signed in.")

    def _collect_file_meta(
        self,
        drive: str,
        path: str,
        collected: list[dict[str, Any]],
    ) -> None:
        encoded = quote(path, safe="/")
        try:
            payload = self.client.get_json(f"{drive}/root:/{encoded}:/children")
        except GraphClientError as exc:
            if exc.status == 404:
                return
            raise
        while True:
            for item in payload.get("value", []):
                name = item.get("name") or ""
                child = f"{path}/{name}" if path else name
                if "folder" in item:
                    self._collect_file_meta(drive, child, collected)
                    continue
                if not name.endswith((".md", ".json")):
                    continue
                item = dict(item)
                item["_path"] = child
                collected.append(item)
            next_link = payload.get("@odata.nextLink")
            if not next_link:
                break
            payload = self.client.get_json(next_link)

    def _download_all(self, drive: str, metas: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if not metas:
            return []

        def load(meta: dict[str, Any]) -> dict[str, Any]:
            path = meta["_path"]
            return {
                "id": meta.get("id") or path,
                "name": meta.get("name") or path.rsplit("/", 1)[-1],
                "library": _library_for(path),
                "text": self._item_text(drive, meta),
                "path": path,
                "webUrl": meta.get("webUrl") or path,
            }

        workers = min(8, len(metas))
        with ThreadPoolExecutor(max_workers=workers) as pool:
            return list(pool.map(load, metas))

    def _item_text(self, drive: str, item: dict[str, Any]) -> str:
        download_url = item.get("@microsoft.graph.downloadUrl")
        getter = getattr(self.client, "get_url_text", None)
        if download_url and callable(getter):
            try:
                return getter(download_url)
            except GraphClientError:
                pass
        return self.client.get_text(f"{drive}/items/{item['id']}/content")


def _libraries_for(doc_type: str | None) -> tuple[str, ...]:
    wanted = (doc_type or "").strip().lower()
    mapping = {
        "spec": ("Specs",),
        "specs": ("Specs",),
        "contract": ("Contracts",),
        "contracts": ("Contracts",),
        "permit": ("Permits",),
        "permits": ("Permits",),
        "drawing": ("Drawings",),
        "drawings": ("Drawings",),
    }
    return mapping.get(wanted, DOC_LIBRARIES)


def _cache_get(path: str) -> list[dict[str, Any]] | None:
    row = _FILE_CACHE.get(_cache_key(path))
    if row is None:
        return None
    stamped, files = row
    if time.time() - stamped > CACHE_TTL_SECONDS:
        _FILE_CACHE.pop(_cache_key(path), None)
        return None
    return files


def _cache_set(path: str, files: list[dict[str, Any]]) -> None:
    _FILE_CACHE[_cache_key(path)] = (time.time(), files)


def _cache_key(path: str) -> str:
    return f"{drive_kind()}:{path}"


def _library_for(path: str) -> str:
    parts = path.replace("\\", "/").split("/")
    if "meetings" in parts:
        return "meetings"
    if "Lists" in parts:
        return "Lists"
    for library in DOC_LIBRARIES:
        if library in parts:
            return library
    return parts[-2] if len(parts) > 1 else ""
