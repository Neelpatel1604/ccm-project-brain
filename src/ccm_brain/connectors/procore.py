"""Procore connector.

Demo: simulated Procore REST responses over local JSON.
Later: swap this class for a Procore OAuth client. Tool code stays the same.
RFIs and submittals read from Procore because it is the source of truth.
"""

from __future__ import annotations

import json
from typing import Any

from ccm_brain.connectors.base import project_dir, relative_data_path


class ProcoreConnector:
    def rest_list(self, items: list[dict[str, Any]], path: str) -> dict[str, Any]:
        return {
            "data": items,
            "path": path,
            "simulated": True,
            "source_system": "procore",
        }

    def list_rfis(self, project: str, overdue_only: bool = False) -> dict[str, Any]:
        root = project_dir(project)
        if root is None:
            return self.rest_list([], "")
        path = root / "procore" / "rfis.json"
        payload = json.loads(path.read_text(encoding="utf-8"))
        rows = []
        for item in payload["rfis"]:
            if item.get("status") != "open":
                continue
            if overdue_only and not item.get("overdue"):
                continue
            row = dict(item)
            row["path"] = relative_data_path(path)
            rows.append(row)
        return self.rest_list(rows, relative_data_path(path))

    def list_submittals(
        self, project: str, spec_section: str | None = None
    ) -> dict[str, Any]:
        root = project_dir(project)
        if root is None:
            return self.rest_list([], "")
        path = root / "procore" / "submittals.json"
        payload = json.loads(path.read_text(encoding="utf-8"))
        wanted = (spec_section or "").strip() or None
        rows = []
        for item in payload["submittals"]:
            if wanted and item.get("spec_section") != wanted:
                continue
            row = dict(item)
            row["path"] = relative_data_path(path)
            rows.append(row)
        return self.rest_list(rows, relative_data_path(path))
