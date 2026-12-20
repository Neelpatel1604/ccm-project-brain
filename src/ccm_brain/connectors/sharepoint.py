"""SharePoint connector.

Demo: simulated Microsoft Graph responses over local SharePoint-like files.
Later: swap this class for a Graph client that uses the signed-in user's
delegated token. Tool code should keep calling this interface.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ccm_brain.connectors.base import project_dir, relative_data_path

DOC_LIBRARIES = ("Specs", "Contracts", "Permits", "Drawings")


class SharePointConnector:
    def graph_list(self, items: list[dict[str, Any]]) -> dict[str, Any]:
        return {
            "@odata.context": "https://graph.microsoft.com/v1.0/$metadata#sites/demo/drive/items",
            "value": items,
            "simulated": True,
        }

    def search_documents(
        self,
        project: str,
        query: str,
        doc_type: str | None = None,
    ) -> dict[str, Any]:
        root = project_dir(project)
        if root is None:
            return self.graph_list([])

        hits: list[dict[str, Any]] = []
        sharepoint = root / "sharepoint"
        tokens = [part for part in query.strip().lower().split() if part]
        wanted = (doc_type or "").strip().lower() or None

        for library in DOC_LIBRARIES:
            folder = sharepoint / library
            if not folder.exists():
                continue
            for path in sorted(folder.glob("*.md")):
                text = path.read_text(encoding="utf-8")
                meta = _front_matter(text)
                current_type = (meta.get("doc_type") or library[:-1]).lower()
                haystack = text.lower()
                if wanted and wanted not in {current_type, library.lower()}:
                    continue
                if tokens and not all(token in haystack for token in tokens):
                    continue
                hits.append(
                    {
                        "id": path.stem,
                        "name": path.name,
                        "doc_type": current_type,
                        "library": library,
                        "excerpt": _excerpt(text, tokens[0] if tokens else ""),
                        "path": relative_data_path(path),
                        "webUrl": f"demo://sharepoint/{relative_data_path(path)}",
                    }
                )
        return self.graph_list(hits)

    def get_deficiencies(self, project: str, trade: str | None = None) -> dict[str, Any]:
        root = project_dir(project)
        if root is None:
            return self.graph_list([])
        path = root / "sharepoint" / "Lists" / "deficiency-log.json"
        payload = json.loads(path.read_text(encoding="utf-8"))
        rows = []
        wanted = (trade or "").strip().lower() or None
        for item in payload["deficiencies"]:
            if item.get("status") != "open":
                continue
            if wanted and item.get("trade", "").lower() != wanted:
                continue
            row = dict(item)
            row["path"] = relative_data_path(path)
            rows.append(row)
        response = self.graph_list(rows)
        response["list"] = "deficiency-log"
        response["path"] = relative_data_path(path)
        return response

    def get_meeting(self, project: str, date: str) -> dict[str, Any] | None:
        root = project_dir(project)
        if root is None:
            return None
        meetings = root / "meetings"
        wanted = date.strip()
        for path in sorted(meetings.glob("*.md")):
            text = path.read_text(encoding="utf-8")
            meta = _front_matter(text)
            if meta.get("date") == wanted or path.name.startswith(wanted):
                return {
                    "path": relative_data_path(path),
                    "date": meta.get("date", wanted),
                    "title": meta.get("title", path.stem),
                    "text": text,
                    "webUrl": f"demo://sharepoint/{relative_data_path(path)}",
                }
        return None


def _front_matter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    meta: dict[str, str] = {}
    for line in parts[1].splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        meta[key.strip()] = value.strip().strip('"')
    return meta


def _excerpt(text: str, needle: str, radius: int = 280) -> str:
    body = text.split("---", 2)[-1].strip()
    if not needle:
        return body[:radius]
    lower = body.lower()
    index = lower.find(needle)
    if index < 0:
        return body[:radius]
    start = max(0, index - 80)
    end = min(len(body), index + radius)
    snippet = body[start:end].strip()
    return snippet
