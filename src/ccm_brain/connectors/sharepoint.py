"""SharePoint connector.

Demo: simulated Microsoft Graph responses over local SharePoint-like files.
Live path: `GraphSharePointConnector` reads the signed-in user's OneDrive or
SharePoint drive through delegated Microsoft Graph.
"""

from __future__ import annotations

import json
from typing import Any

from ccm_brain.connectors.base import project_dir, relative_data_path
from ccm_brain.connectors.documents import (
    DOC_LIBRARIES,
    graph_list,
    match_meeting,
    open_deficiencies,
    search_files,
)

LOCAL_CONTEXT = "https://graph.microsoft.com/v1.0/$metadata#sites/demo/drive/items"


class SharePointConnector:
    def graph_list(self, items: list[dict[str, Any]]) -> dict[str, Any]:
        return graph_list(items, simulated=True, context=LOCAL_CONTEXT)

    def search_documents(
        self,
        project: str,
        query: str,
        doc_type: str | None = None,
    ) -> dict[str, Any]:
        return self.graph_list(search_files(self._doc_files(project), query, doc_type))

    def get_deficiencies(self, project: str, trade: str | None = None) -> dict[str, Any]:
        root = project_dir(project)
        if root is None:
            response = self.graph_list([])
            response["list"] = "deficiency-log"
            return response
        path = root / "sharepoint" / "Lists" / "deficiency-log.json"
        payload = json.loads(path.read_text(encoding="utf-8"))
        rel = relative_data_path(path)
        rows = open_deficiencies(payload, rel, trade)
        response = self.graph_list(rows)
        response["list"] = "deficiency-log"
        response["path"] = rel
        return response

    def get_meeting(self, project: str, date: str) -> dict[str, Any] | None:
        return match_meeting(self._meeting_files(project), date)

    def _doc_files(self, project: str) -> list[dict[str, Any]]:
        root = project_dir(project)
        if root is None:
            return []
        files: list[dict[str, Any]] = []
        sharepoint = root / "sharepoint"
        for library in DOC_LIBRARIES:
            folder = sharepoint / library
            if not folder.exists():
                continue
            for path in sorted(folder.glob("*.md")):
                rel = relative_data_path(path)
                files.append(
                    {
                        "id": path.stem,
                        "name": path.name,
                        "library": library,
                        "text": path.read_text(encoding="utf-8"),
                        "path": rel,
                        "webUrl": f"demo://sharepoint/{rel}",
                    }
                )
        return files

    def _meeting_files(self, project: str) -> list[dict[str, Any]]:
        root = project_dir(project)
        if root is None:
            return []
        files: list[dict[str, Any]] = []
        meetings = root / "meetings"
        if not meetings.exists():
            return []
        for path in sorted(meetings.glob("*.md")):
            rel = relative_data_path(path)
            files.append(
                {
                    "id": path.stem,
                    "name": path.name,
                    "library": "meetings",
                    "text": path.read_text(encoding="utf-8"),
                    "path": rel,
                    "webUrl": f"demo://sharepoint/{rel}",
                }
            )
        return files
