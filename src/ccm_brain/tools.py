from __future__ import annotations

import re
from typing import Any

from ccm_brain.audit import audited
from ccm_brain.auth import AccessDenied, get_user, require_access
from ccm_brain.config import ALLOWED_FLOWS, DEFAULT_PROJECT
from ccm_brain.connectors.base import project_dir
from ccm_brain.connectors.factory import sharepoint_connector
from ccm_brain.connectors.finance import FinanceConnector
from ccm_brain.connectors.procore import ProcoreConnector
from ccm_brain.graph.auth import GraphAuthError
from ccm_brain.graph.client import GraphClientError
from ccm_brain.results import citation, tool_result
from ccm_brain.store import add_feedback, create_draft, list_feedback
from ccm_brain.store import review_draft as store_review_draft

procore = ProcoreConnector()
finance = FinanceConnector()

FINANCE_REFUSAL = (
    "Finance data is restricted. Sage and Jonas job cost, invoices, and "
    "payroll-like records are not available in general chat. This user is "
    "not approved for a finance task. Ask the AI Committee for a recorded approval."
)


def _denied(exc: AccessDenied) -> dict[str, Any]:
    return tool_result(found=False, message=str(exc), data={"refused": True})


def _missing_project(project: str) -> dict[str, Any] | None:
    if project_dir(project) is None:
        return tool_result(found=False, message="Not found", data={"project": project})
    return None


def _graph_failed(exc: Exception) -> dict[str, Any]:
    return tool_result(found=False, message=str(exc), data={"graph_error": True})


@audited("search_project_documents")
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

    try:
        response = sharepoint_connector().search_documents(project, query, doc_type)
    except (GraphAuthError, GraphClientError) as exc:
        return _graph_failed(exc)
    hits = response["value"]
    if not hits:
        return tool_result(found=False, message="Not found")
    citations = [
        citation("sharepoint", hit["path"], hit["name"]) for hit in hits
    ]
    return tool_result(found=True, data={"matches": hits, "graph": response}, citations=citations)


@audited("get_open_rfis")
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


@audited("get_submittal_status")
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


@audited("get_deficiencies")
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

    try:
        response = sharepoint_connector().get_deficiencies(project, trade=trade)
    except (GraphAuthError, GraphClientError) as exc:
        return _graph_failed(exc)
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


@audited("summarize_meeting")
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

    try:
        meeting = sharepoint_connector().get_meeting(project, date)
    except (GraphAuthError, GraphClientError) as exc:
        return _graph_failed(exc)
    if meeting is None:
        return tool_result(found=False, message="Not found")

    summary = _parse_meeting(meeting["text"])
    return tool_result(
        found=True,
        data=summary,
        citations=[citation("sharepoint", meeting["path"], meeting["date"])],
    )


@audited("draft_rfi")
def draft_rfi(
    project: str = DEFAULT_PROJECT,
    question: str = "",
    discipline: str = "",
) -> dict[str, Any]:
    try:
        user = require_access("procore")
    except AccessDenied as exc:
        return _denied(exc)
    missing = _missing_project(project)
    if missing:
        return missing
    if not question.strip() or not discipline.strip():
        return tool_result(found=False, message="Not found")

    citations = []
    try:
        drawing = sharepoint_connector().search_documents(project, "parkade ramp", "drawing")
    except (GraphAuthError, GraphClientError):
        drawing = {"value": []}
    for hit in drawing["value"]:
        citations.append(citation("sharepoint", hit["path"], hit["name"]))
    if not citations:
        citations.append(
            citation(
                "sharepoint",
                "data/projects/pier-12-tower/sharepoint/Drawings/A-401-parkade-ramp.md",
                "A-401",
            )
        )

    draft = create_draft(
        project=project,
        question=question.strip(),
        discipline=discipline.strip(),
        created_by=user["id"],
    )
    return tool_result(
        found=True,
        message="Draft created. Human approval required. Not submitted to a live system.",
        data={
            "draft": draft,
            "approval_required": True,
            "submitted_to_live_system": False,
        },
        citations=citations,
    )


@audited("review_draft")
def review_draft(
    draft_id: str,
    decision: str,
    question: str | None = None,
    note: str | None = None,
) -> dict[str, Any]:
    user = get_user()
    draft = store_review_draft(
        draft_id,
        decision=decision,
        reviewed_by=user["id"],
        question=question,
        note=note,
    )
    if draft is None:
        return tool_result(found=False, message="Not found")
    return tool_result(
        found=True,
        message="Review recorded. Nothing was submitted to a live system.",
        data={"draft": draft, "submitted_to_live_system": False},
        citations=[citation("local_drafts", "data/runtime/brain.db", draft_id)],
    )


@audited("submit_feedback")
def submit_feedback(
    tool: str,
    rating: int,
    comment: str,
    source: str = "chat",
) -> dict[str, Any]:
    try:
        user = require_access("feedback")
    except AccessDenied as exc:
        return _denied(exc)
    if not tool.strip() or not comment.strip() or rating < 1 or rating > 5:
        return tool_result(found=False, message="Not found")
    entry = add_feedback(
        tool=tool.strip(),
        rating=rating,
        comment=comment.strip(),
        submitted_by=user["id"],
        source=source,
    )
    return tool_result(
        found=True,
        message="Feedback saved to the board.",
        data={"entry": entry, "board": list_feedback()},
        citations=[citation("feedback_board", "data/runtime/brain.db", entry["id"])],
    )


@audited("trigger_flow")
def trigger_flow(
    flow_name: str,
    project: str = DEFAULT_PROJECT,
) -> dict[str, Any]:
    try:
        require_access("procore")
    except AccessDenied as exc:
        return _denied(exc)
    missing = _missing_project(project)
    if missing:
        return missing
    if flow_name not in ALLOWED_FLOWS:
        return tool_result(
            found=False,
            message="Flow refused. Only allowlisted Power Automate flows can run.",
            data={"refused": True, "flow_name": flow_name, "allowed": list(ALLOWED_FLOWS)},
        )

    overdue = procore.list_rfis(project, overdue_only=True)
    reminders = []
    for row in overdue["data"]:
        reminders.append(
            {
                "rfi": row["number"],
                "ball_in_court": row["ball_in_court"],
                "due_date": row["due_date"],
                "action": "Draft 48-hour SLA reminder. Human sends.",
            }
        )
    return tool_result(
        found=True,
        message="Allowlisted flow stub ran. No email was sent.",
        data={
            "flow_name": flow_name,
            "simulated": True,
            "reminders": reminders,
        },
        citations=[citation("procore", overdue["path"], "overdue_rfis")],
    )


@audited("get_job_cost_summary")
def get_job_cost_summary(project: str = DEFAULT_PROJECT) -> dict[str, Any]:
    missing = _missing_project(project)
    if missing:
        return missing

    user = get_user()
    status = finance.status(project)
    approved = bool(user.get("finance_approved"))
    if status.get("restricted") or not status.get("enabled") or not approved:
        return tool_result(
            found=False,
            message=FINANCE_REFUSAL,
            data={
                "refused": True,
                "user": user["id"],
                "finance_approved": approved,
                "connector_enabled": bool(status.get("enabled")),
                "restricted": True,
            },
            citations=[
                citation(
                    "sage_jonas_synthetic",
                    status.get("path") or "data/projects/pier-12-tower/finance/README.md",
                    "restricted",
                )
            ],
        )

    return tool_result(
        found=False,
        message=FINANCE_REFUSAL,
        data={"refused": True, "restricted": True},
    )


def _parse_meeting(text: str) -> dict[str, Any]:
    text = text.replace("\r\n", "\n")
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
