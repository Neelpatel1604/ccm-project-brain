"""Restricted Sage/Jonas-style finance connector.

Disabled by default. Tools must not return raw rows to chat unless a later
slice adds an approved summary path. This connector exists so the refusal
path is real, not a missing feature.
"""

from __future__ import annotations

import json
import os
from typing import Any

from ccm_brain.connectors.base import project_dir, relative_data_path


class FinanceConnector:
    def status(self, project: str) -> dict[str, Any]:
        root = project_dir(project)
        if root is None:
            return {
                "available": False,
                "enabled": False,
                "restricted": True,
                "path": "",
            }
        path = root / "finance" / "job-cost.json"
        payload = json.loads(path.read_text(encoding="utf-8"))
        env_enabled = os.environ.get("CCM_FINANCE_ENABLED", "").lower() in {
            "1",
            "true",
            "yes",
        }
        default_enabled = bool(payload.get("enabled_by_default", False))
        return {
            "available": True,
            "enabled": default_enabled or env_enabled,
            "restricted": bool(payload.get("restricted", True)),
            "enabled_by_default": default_enabled,
            "classification": payload.get("classification", "finance"),
            "path": relative_data_path(path),
            "source_system": payload.get("source_system", "sage_jonas_synthetic"),
        }

    def read_rows(self, project: str) -> dict[str, Any]:
        """Internal read. Callers must refuse before exposing this to chat."""
        root = project_dir(project)
        if root is None:
            return {}
        path = root / "finance" / "job-cost.json"
        return json.loads(path.read_text(encoding="utf-8"))
