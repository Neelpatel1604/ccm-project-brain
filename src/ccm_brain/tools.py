from __future__ import annotations

import re
from typing import Any

from ccm_brain.auth import AccessDenied, require_access
from ccm_brain.config import DEFAULT_PROJECT
from ccm_brain.connectors.base import project_dir
from ccm_brain.connectors.procore import ProcoreConnector
from ccm_brain.connectors.sharepoint import SharePointConnector
from ccm_brain.results import citation, tool_result

sharepoint = SharePointConnector()
procore = ProcoreConnector()


def _denied(exc: AccessDenied) -> dict[str, Any]:
    return tool_result(found=False, message=str(exc), data={"refused": True})


def _missing_project(project: str) -> dict[str, Any] | None:
    if project_dir(project) is None:
        return tool_result(found=False, message="Not found", data={"project": project})
    return None


def search_project_documents(
    project: str = DEFAULT_PROJECT,
    query: str = "",
    doc_type: str | None = None,
) -> dict[str, Any]:
    try:
        require_access("sharepoint")
    except AccessDenied as exc:
        return _denied(exc)
    missing = _missing_project(project)
    if missing:
        return missing
    if not query.strip():
        return tool_result(found=False, message="Not found")

    response = sharepoint.search_documents(project, query, doc_type)
    hits = response["value"]
    if not hits:
        return tool_result(found=False, message="Not found")
    citations = [
        citation("sharepoint", hit["path"], hit["name"]) for hit in hits
    ]
    return tool_result(found=True, data={"matches": hits, "graph": response}, citations=citations)


def get_open_rfis(
    project: str = DEFAULT_PROJECT,
    overdue_only: bool = False,
) -> dict[str, Any]:
    try:
        require_access("procore")
    except AccessDenied as exc:
        return _denied(exc)
    missing = _missing_project(project)
    if missing:
        return missing

    response = procore.list_rfis(project, overdue_only=overdue_only)
    rows = response["data"]
    if not rows:
        return tool_result(found=False, message="Not found")
    citations = [
        citation("procore", response["path"], row["number"]) for row in rows
    ]
    return tool_result(
        found=True,
        data={"rfis": rows, "overdue_only": overdue_only, "procore": response},
        citations=citations,
    )


def get_submittal_status(
    project: str = DEFAULT_PROJECT,
    spec_section: str | None = None,
) -> dict[str, Any]:
    try:
        require_access("procore")
    except AccessDenied as exc:
        return _denied(exc)
    missing = _missing_project(project)
    if missing:
        return missing

    response = procore.list_submittals(project, spec_section=spec_section)
    rows = response["data"]
    if not rows:
        return tool_result(found=False, message="Not found")
    citations = [
        citation("procore", response["path"], row["number"]) for row in rows
    ]
    return tool_result(
        found=True,
        data={"submittals": rows, "procore": response},
        citations=citations,
    )


def get_deficiencies(
    project: str = DEFAULT_PROJECT,
    trade: str | None = None,
) -> dict[str, Any]:
    try:
        require_access("sharepoint")
    except AccessDenied as exc:
        return _denied(exc)
    missing = _missing_project(project)
    if missing:
        return missing

    response = sharepoint.get_deficiencies(project, trade=trade)
    rows = response["value"]
    if not rows:
        return tool_result(found=False, message="Not found")
    citations = [
        citation("sharepoint", response["path"], row["id"]) for row in rows
    ]
    return tool_result(
        found=True,
        data={"deficiencies": rows, "graph": response},
        citations=citations,
    )


def summarize_meeting(
    project: str = DEFAULT_PROJECT,
    date: str = "2026-12-18",
) -> dict[str, Any]:
    try:
        require_access("sharepoint")
    except AccessDenied as exc:
        return _denied(exc)
    missing = _missing_project(project)
    if missing:
        return missing

    meeting = sharepoint.get_meeting(project, date)
    if meeting is None:
        return tool_result(found=False, message="Not found")

    summary = _parse_meeting(meeting["text"])
    return tool_result(
        found=True,
        data=summary,
        citations=[citation("sharepoint", meeting["path"], meeting["date"])],
    )


def _parse_meeting(text: str) -> dict[str, Any]:
    decisions = _section_bullets(text, "Decisions")
    actions = _action_rows(text)
    return {
        "decisions": decisions,
        "action_items": actions,
        "source_excerpt": text.split("---", 2)[-1].strip()[:500],
    }


def _section_bullets(text: str, heading: str) -> list[str]:
    pattern = rf"## {re.escape(heading)}\n(.*?)(?:\n## |\Z)"
    match = re.search(pattern, text, flags=re.S)
    if not match:
        return []
    items = []
    for line in match.group(1).splitlines():
        stripped = line.strip()
        if stripped.startswith("- "):
            items.append(stripped[2:])
        elif stripped[:1].isdigit() and ". " in stripped:
            items.append(stripped.split(". ", 1)[1])
    return items


def _action_rows(text: str) -> list[dict[str, str]]:
    rows = []
    for line in text.splitlines():
        if not line.startswith("|") or "---" in line or line.lower().startswith("| action"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) >= 3:
            rows.append({"action": cells[0], "owner": cells[1], "due": cells[2]})
    return rows
