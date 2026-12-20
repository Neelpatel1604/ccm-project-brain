"""SharePoint-shaped reads over a live OneDrive or SharePoint drive."""

from __future__ import annotations

import json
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


class GraphSharePointConnector:
    def __init__(self, client: GraphClient | None = None) -> None:
        self.client = client or GraphClient()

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
        files = [item for item in self._project_files() if item["library"] in DOC_LIBRARIES]
        return self.graph_list(search_files(files, query, doc_type))

    def get_deficiencies(self, project: str, trade: str | None = None) -> dict[str, Any]:
        path = f"{folder()}/sharepoint/Lists/deficiency-log.json"
        item = self._file_by_path(path)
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
        files = [item for item in self._project_files() if item["library"] == "meetings"]
        return match_meeting(files, date)

    def _project_files(self) -> list[dict[str, Any]]:
        try:
            drive = self.client.drive_base()
        except (GraphAuthError, GraphClientError):
            raise
        root = folder()
        collected: list[dict[str, Any]] = []
        self._walk(drive, root, collected)
        return collected

    def _walk(self, drive: str, path: str, collected: list[dict[str, Any]]) -> None:
        encoded = quote(path, safe="/")
        try:
            payload = self.client.get_json(f"{drive}/root:/{encoded}:/children")
        except GraphClientError as exc:
            if exc.status == 404:
                return
            raise
        for item in payload.get("value", []):
            name = item.get("name") or ""
            child = f"{path}/{name}" if path else name
            if "folder" in item:
                self._walk(drive, child, collected)
                continue
            if not name.endswith((".md", ".json")):
                continue
            text = self.client.get_text(f"{drive}/items/{item['id']}/content")
            library = _library_for(child)
            collected.append(
                {
                    "id": item.get("id") or name,
                    "name": name,
                    "library": library,
                    "text": text,
                    "path": child,
                    "webUrl": item.get("webUrl") or child,
                }
            )
        next_link = payload.get("@odata.nextLink")
        while next_link:
            payload = self.client.get_json(next_link)
            for item in payload.get("value", []):
                name = item.get("name") or ""
                child = f"{path}/{name}" if path else name
                if "folder" in item:
                    self._walk(drive, child, collected)
                    continue
                if not name.endswith((".md", ".json")):
                    continue
                text = self.client.get_text(f"{drive}/items/{item['id']}/content")
                collected.append(
                    {
                        "id": item.get("id") or name,
                        "name": name,
                        "library": _library_for(child),
                        "text": text,
                        "path": child,
                        "webUrl": item.get("webUrl") or child,
                    }
                )
            next_link = payload.get("@odata.nextLink")

    def _file_by_path(self, path: str) -> dict[str, Any] | None:
        for item in self._project_files():
            if item["path"] == path:
                return item
        return None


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
