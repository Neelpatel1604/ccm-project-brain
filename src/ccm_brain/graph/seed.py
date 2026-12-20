"""Upload synthetic Pier 12 SharePoint and meeting files to the signed-in drive."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from urllib.parse import quote

from ccm_brain.config import DEFAULT_PROJECT, PROJECTS_DIR
from ccm_brain.graph.client import GraphClient, GraphClientError
from ccm_brain.graph.settings import folder

SEED_DIRS = ("sharepoint", "meetings")


def seed_project_files(
    client: GraphClient | None = None,
    project: str = DEFAULT_PROJECT,
) -> dict[str, Any]:
    graph = client or GraphClient()
    drive = graph.drive_base()
    root = PROJECTS_DIR / project
    uploaded = []
    for dirname in SEED_DIRS:
        source = root / dirname
        if not source.exists():
            continue
        for path in sorted(source.rglob("*")):
            if not path.is_file():
                continue
            relative = path.relative_to(root).as_posix()
            remote = f"{folder()}/{relative}"
            _ensure_parent(graph, drive, remote)
            encoded = quote(remote, safe="/")
            content_type = "application/json" if path.suffix == ".json" else "text/markdown"
            graph.put_bytes(
                f"{drive}/root:/{encoded}:/content",
                path.read_bytes(),
                content_type,
            )
            uploaded.append(remote)
    return {
        "drive": drive,
        "folder": folder(),
        "uploaded": uploaded,
        "count": len(uploaded),
    }


def _ensure_parent(graph: GraphClient, drive: str, remote_path: str) -> None:
    parts = Path(remote_path).as_posix().split("/")[:-1]
    current = ""
    for part in parts:
        parent = current
        current = f"{current}/{part}" if current else part
        encoded = quote(current, safe="/")
        try:
            graph.get_json(f"{drive}/root:/{encoded}")
            continue
        except GraphClientError as exc:
            if exc.status != 404:
                raise
        body = {
            "name": part,
            "folder": {},
            "@microsoft.graph.conflictBehavior": "replace",
        }
        if parent:
            parent_encoded = quote(parent, safe="/")
            graph.post_json(f"{drive}/root:/{parent_encoded}:/children", body)
        else:
            graph.post_json(f"{drive}/root/children", body)
