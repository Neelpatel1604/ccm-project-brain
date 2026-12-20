import json
from pathlib import Path

from fastapi import FastAPI, Form, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles

from ccm_brain import tools
from ccm_brain.auth import get_user, known_user, set_request_user
from ccm_brain.config import FEEDBACK_TOOL_LABELS, FEEDBACK_TOOLS
from ccm_brain.graph.auth import GraphAuthError, finish_auth_flow, logout, start_auth_flow
from ccm_brain.graph.client import GraphClientError
from ccm_brain.graph.seed import seed_project_files
from ccm_brain.graph.settings import honesty_text
from ccm_brain.graph.status import graph_status
from ccm_brain.measurement import snapshot
from ccm_brain.store import feedback_by_status, list_audit, list_drafts, list_feedback
from ccm_brain.ui import e, page, status_pill

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(
    title="CCM Project Brain",
    description="Local FastAPI wrapper for the synthetic MCP tools.",
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.middleware("http")
async def demo_user_middleware(request: Request, call_next):
    cookie_user = request.cookies.get("ccm_demo_user")
    set_request_user(cookie_user if cookie_user and known_user(cookie_user) else None)
    try:
        return await call_next(request)
    finally:
        set_request_user(None)


@app.post("/session/user")
def switch_demo_user(user_id: str = Form(...), next: str = Form("/")) -> RedirectResponse:
    target = next if next.startswith("/") else "/"
    response = RedirectResponse(target, status_code=303)
    if known_user(user_id):
        response.set_cookie("ccm_demo_user", user_id, httponly=True, samesite="lax")
    return response


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "honesty": honesty_text()}


@app.get("/graph/status")
def graph_status_json() -> dict:
    return graph_status()


@app.get("/auth/microsoft")
def microsoft_login() -> Response:
    try:
        return RedirectResponse(start_auth_flow(), status_code=302)
    except GraphAuthError as exc:
        return HTMLResponse(page("Microsoft Graph", f"<article class='card'><p>{e(exc)}</p></article>", "/"))


@app.get("/auth/microsoft/callback")
def microsoft_callback(request: Request) -> Response:
    try:
        finish_auth_flow({key: value for key, value in request.query_params.items()})
    except GraphAuthError as exc:
        return HTMLResponse(page("Microsoft Graph", f"<article class='card'><p>{e(exc)}</p></article>", "/"))
    return RedirectResponse("/?graph=signed-in", status_code=303)


@app.post("/auth/microsoft/logout")
def microsoft_logout() -> RedirectResponse:
    logout()
    return RedirectResponse("/", status_code=303)


@app.post("/graph/seed")
def graph_seed() -> Response:
    try:
        seed_project_files()
    except (GraphAuthError, GraphClientError) as exc:
        return HTMLResponse(page("Microsoft Graph", f"<article class='card'><p>{e(exc)}</p></article>", "/"))
    return RedirectResponse("/?graph=seeded", status_code=303)


@app.get("/", response_class=HTMLResponse)
def overview_page() -> str:
    user = get_user()
    graph = graph_status()
    rfis = tools.get_open_rfis(overdue_only=True)
    finance = tools.get_job_cost_summary()
    drafts = list_drafts()
    pending = [row for row in drafts if row["status"] == "pending_approval"]
    measure = snapshot()
    feedback = list_feedback()

    rfi_rows = []
    if rfis.get("found"):
        for row in rfis["data"]["rfis"]:
            rfi_rows.append(
                "<tr>"
                f"<td>{e(row['number'])}</td>"
                f"<td>{e(row['question'])}</td>"
                f"<td>{e(row['ball_in_court'])}</td>"
                f"<td>{e(row['due_date'])}</td>"
                f"<td>{status_pill('overdue')}</td>"
                "</tr>"
            )
        rfi_table = (
            "<div class='table-wrap'><table>"
            "<tr><th>RFI</th><th>Question</th><th>Ball in court</th><th>Due</th><th>Status</th></tr>"
            f"{''.join(rfi_rows)}</table></div>"
        )
        citation = rfis["citations"][0]["path"] if rfis.get("citations") else ""
        rfi_note = f"<p class='note'>Source: {e(citation)}</p>"
    else:
        rfi_table = f"<p>{e(rfis.get('message') or 'Not found')}</p>"
        rfi_note = ""

    body = f"""
    <section class="grid stats">
      <article class="card stat"><span class="muted">Overdue RFIs</span><strong>{len(rfis.get('data', {}).get('rfis', [])) if rfis.get('found') else 0}</strong></article>
      <article class="card stat"><span class="muted">Pending drafts</span><strong>{len(pending)}</strong></article>
      <article class="card stat"><span class="muted">Feedback rows</span><strong>{len(feedback)}</strong></article>
      <article class="card stat"><span class="muted">Tool uses</span><strong>{measure['total_uses']}</strong></article>
    </section>
    <div class="section-head">
      <h2>Overdue RFIs</h2>
      <a href="/drafts">Review drafts</a>
    </div>
    {rfi_table}
    {rfi_note}
    <div class="section-head"><h2>Microsoft Graph</h2></div>
    {_graph_card(graph)}
    <div class="section-head"><h2>Governance check</h2></div>
    <article class="card">
      <p>{e(finance.get('message'))}</p>
      <p class="note">Signed in as {e(user['id'])}. Finance stays refused for non-approved users.</p>
    </article>
    """
    return page("Overview", body, "/")


@app.get("/tools/measurement")
def measurement_json() -> dict:
    return snapshot()


@app.get("/tools/search_project_documents")
def search_project_documents(
    query: str,
    project: str = "pier-12-tower",
    doc_type: str | None = None,
) -> dict:
    return tools.search_project_documents(project=project, query=query, doc_type=doc_type)


@app.get("/tools/get_open_rfis")
def get_open_rfis(
    project: str = "pier-12-tower",
    overdue_only: bool = Query(False),
) -> dict:
    return tools.get_open_rfis(project=project, overdue_only=overdue_only)


@app.get("/tools/get_submittal_status")
def get_submittal_status(
    project: str = "pier-12-tower",
    spec_section: str | None = None,
) -> dict:
    return tools.get_submittal_status(project=project, spec_section=spec_section)


@app.get("/tools/get_deficiencies")
def get_deficiencies(
    project: str = "pier-12-tower",
    trade: str | None = None,
) -> dict:
    return tools.get_deficiencies(project=project, trade=trade)


@app.get("/tools/summarize_meeting")
def summarize_meeting(
    project: str = "pier-12-tower",
    date: str = "2026-12-18",
) -> dict:
    return tools.summarize_meeting(project=project, date=date)


@app.post("/tools/submit_feedback")
def submit_feedback_api(tool: str, rating: int, comment: str) -> dict:
    return tools.submit_feedback(tool=tool, rating=rating, comment=comment, source="page")


@app.post("/tools/trigger_flow")
def trigger_flow_api(flow_name: str, project: str = "pier-12-tower") -> dict:
    return tools.trigger_flow(flow_name=flow_name, project=project)


@app.get("/power-apps/daily-report", response_class=HTMLResponse)
def daily_report_mock() -> str:
    body = """
    <article class="card">
      <p>Power Apps design mock for V1. This is not a shipped Power Apps app.</p>
      <form class="stack daily-form">
        <label>Project <input value="Pier 12 Tower" readonly></label>
        <label>Date <input value="2026-12-19" readonly></label>
        <label>Weather <input placeholder="Clear, 2 C"></label>
        <label>Work completed <textarea rows="3"></textarea></label>
        <label>Labour on site <input></label>
        <label>Photos <input type="file"></label>
        <label>Notes <textarea rows="3"></textarea></label>
        <button type="button">Save draft for supervisor approval</button>
      </form>
    </article>
    """
    return page("Daily report form mock", body, "/power-apps/daily-report")


@app.get("/tools/get_job_cost_summary")
def get_job_cost_summary(project: str = "pier-12-tower") -> dict:
    return tools.get_job_cost_summary(project=project)


@app.post("/tools/draft_rfi")
def draft_rfi(
    question: str,
    discipline: str,
    project: str = "pier-12-tower",
) -> dict:
    return tools.draft_rfi(project=project, question=question, discipline=discipline)


@app.get("/drafts", response_class=HTMLResponse)
def drafts_page() -> str:
    rows = list_drafts()
    items = []
    for draft in rows:
        items.append(
            f"""
            <article class="draft-card">
              <div class="section-head">
                <h2>{e(draft['id'])}</h2>
                {status_pill(draft['status'])}
              </div>
              <p>{e(draft['question'])}</p>
              <p class="note">Discipline: {e(draft['discipline'])} · Asked by: {e(draft['created_by'])}</p>
              <div class="actions">
                <div class="action-row">
                  <form method="post" action="/drafts/{e(draft['id'])}/review">
                    <input type="hidden" name="decision" value="approve">
                    <button type="submit">Approve locally</button>
                  </form>
                  <form method="post" action="/drafts/{e(draft['id'])}/review">
                    <input type="hidden" name="decision" value="reject">
                    <button class="danger" type="submit">Reject</button>
                  </form>
                </div>
                <form class="edit-row" method="post" action="/drafts/{e(draft['id'])}/review">
                  <input type="hidden" name="decision" value="edit">
                  <input name="question" value="{e(draft['question'])}">
                  <button class="secondary" type="submit">Save edit</button>
                </form>
              </div>
            </article>
            """
        )
    body = (
        "<p class='note'>Approval is local only. Nothing is submitted to Procore or CCM.</p>"
        + ("".join(items) or "<article class='card'><p>No drafts yet.</p></article>")
    )
    return page("RFI drafts", body, "/drafts")


@app.post("/drafts/{draft_id}/review")
def review_draft_form(
    draft_id: str,
    decision: str = Form(...),
    question: str | None = Form(None),
) -> RedirectResponse:
    tools.review_draft(draft_id=draft_id, decision=decision, question=question)
    return RedirectResponse("/drafts", status_code=303)


@app.get("/audit", response_class=HTMLResponse)
def audit_page() -> str:
    rows = list_audit()
    items = []
    for row in rows:
        items.append(
            "<tr>"
            f"<td class='nowrap'>{e(row['timestamp'])}</td>"
            f"<td>{e(row['asked_by'])}</td>"
            f"<td class='tool-name'>{e(row['tool'])}</td>"
            f"<td>{_audit_cell(row['data_returned'])}</td>"
            "</tr>"
        )
    body_rows = "".join(items) or "<tr><td colspan='4'>No audit rows yet.</td></tr>"
    body = f"""
    <p class="note">Who asked, which tool, what came back, timestamp.</p>
    <div class="table-wrap">
      <table>
        <tr><th>Timestamp</th><th>Who</th><th>Tool</th><th>Data returned</th></tr>
        {body_rows}
      </table>
    </div>
    """
    return page("Audit log", body, "/audit")


@app.get("/feedback", response_class=HTMLResponse)
def feedback_page() -> str:
    columns = feedback_by_status()
    labels = [
        ("new", "New"),
        ("triaged", "Triaged"),
        ("in_progress", "In progress"),
        ("shipped", "Shipped"),
    ]
    rendered = []
    for key, title in labels:
        cards = []
        entries = columns.get(key, [])
        for entry in entries:
            owner = entry.get("owner") or "Unassigned"
            tool_label = FEEDBACK_TOOL_LABELS.get(entry["tool"], entry["tool"])
            cards.append(
                "<article class='feedback-card'>"
                "<div class='card-top'>"
                f"<strong>{e(entry['id'])}</strong> {status_pill(entry['status'])}"
                "</div>"
                f"<p class='tool-label'>{e(tool_label)}</p>"
                f"<p class='tool-name'>{e(entry['tool'])}</p>"
                f"<p class='stars' aria-label='Rating {e(entry['rating'])} of 5'>{_stars(int(entry['rating']))}</p>"
                f"<p class='comment'>{e(entry['comment'])}</p>"
                f"<p class='note'>{e(entry['submitted_by'])} via {e(entry['source'])}</p>"
                f"<p class='note'>{e(entry['date'])} · {e(owner)}</p>"
                "</article>"
            )
        rendered.append(
            f"<section class='column card column-{e(key)}'><h2>{e(title)} <span class='count'>{len(entries)}</span></h2>"
            f"{''.join(cards) or '<p class=\"note\">None</p>'}</section>"
        )
    tool_options = "".join(
        f'<option value="{e(tool_id)}">{e(label)}</option>'
        for tool_id, label in FEEDBACK_TOOLS
    )
    rating_options = "".join(
        f'<option value="{score}">{score} / 5</option>' for score in range(5, 0, -1)
    )
    body = f"""
    <p class="note">Submit from this page or from chat. Both land on this board.</p>
    <article class="card feedback-form-card">
      <h2>Submit feedback</h2>
      <form class="feedback-form" method="post" action="/feedback">
        <label>Tool
          <select name="tool" required>
            <option value="">Select a tool</option>
            {tool_options}
          </select>
        </label>
        <label>Rating
          <select name="rating" required>
            {rating_options}
          </select>
        </label>
        <label class="comment-field">Comment
          <textarea name="comment" rows="3" required placeholder="What did you try, and what happened?"></textarea>
        </label>
        <button type="submit">Submit feedback</button>
      </form>
    </article>
    <div class="section-head"><h2>Board</h2></div>
    <div class="board">{''.join(rendered)}</div>
    """
    return page("Feedback board", body, "/feedback")


@app.get("/measurement", response_class=HTMLResponse)
def measurement_page() -> str:
    data = snapshot()
    rows = []
    for tool in data["tools"]:
        rows.append(
            "<tr>"
            f"<td>{e(tool['tool'])}</td>"
            f"<td>{e(tool['uses'])}</td>"
            f"<td>{e(tool['unique_users'])}</td>"
            f"<td>{e(tool['manual_baseline_minutes'])}</td>"
            f"<td>{e(tool['tool_estimate_minutes'])}</td>"
            f"<td>{e(tool['time_saved_minutes_estimate'])}</td>"
            f"<td>{e(tool['average_rating'])}</td>"
            "</tr>"
        )
    body_rows = "".join(rows) or "<tr><td colspan='7'>No tool uses yet.</td></tr>"
    body = f"""
    <p class="note">{e(data['honesty'])}</p>
    <section class="grid stats">
      <article class="card stat"><span class="muted">Total uses</span><strong>{e(data['total_uses'])}</strong></article>
      <article class="card stat"><span class="muted">Minutes saved estimate</span><strong>{e(data['total_time_saved_minutes_estimate'])}</strong></article>
    </section>
    <div class="section-head"><h2>Uses by tool</h2></div>
    <div class="table-wrap">
      <table>
        <tr>
          <th>Tool</th><th>Uses</th><th>Unique users</th>
          <th>Manual baseline (min)</th><th>Tool estimate (min)</th>
          <th>Time saved estimate (min)</th><th>Average rating</th>
        </tr>
        {body_rows}
      </table>
    </div>
    """
    return page("Measurement dashboard", body, "/measurement")


@app.post("/feedback")
def feedback_submit(
    tool: str = Form(...),
    rating: int = Form(...),
    comment: str = Form(...),
) -> RedirectResponse:
    tools.submit_feedback(tool=tool, rating=rating, comment=comment, source="page")
    return RedirectResponse("/feedback", status_code=303)


def _graph_card(status: dict) -> str:
    account = status.get("account") or {}
    signed = "Signed in" if status.get("signed_in") else "Not signed in"
    mode = status.get("connector") or "local"
    drive = status.get("drive") or "onedrive"
    folder = status.get("folder") or ""
    who = account.get("username") or "No Microsoft account"
    actions = []
    if status.get("graph_enabled") and status.get("client_id_set") and not status.get("signed_in"):
        actions.append('<p><a class="button-link" href="/auth/microsoft">Connect Microsoft</a></p>')
    if status.get("signed_in"):
        actions.append(
            '<form method="post" action="/graph/seed"><button type="submit">Upload Pier 12 files</button></form>'
        )
        actions.append(
            '<form method="post" action="/auth/microsoft/logout"><button class="secondary" type="submit">Disconnect Microsoft</button></form>'
        )
    note = (
        "Local synthetic folders are the default. Set CCM_CONNECTOR=graph to read OneDrive or SharePoint."
        if mode != "graph"
        else "Graph mode reads the signed-in user's drive. Files stay synthetic Pier 12 content."
    )
    if mode == "graph" and not status.get("client_id_set"):
        note = "Set AZURE_CLIENT_ID in .env before Microsoft sign-in."
    return (
        "<article class='card graph-card'>"
        f"<p><strong>{e(mode)}</strong> · {e(drive)} · {e(signed)}</p>"
        f"<p class='note'>Folder: {e(folder)}</p>"
        f"<p class='note'>{e(who)}</p>"
        f"<p class='note'>{e(note)}</p>"
        f"<div class='actions'>{''.join(actions)}</div>"
        "</article>"
    )


def _stars(rating: int) -> str:
    filled = max(0, min(5, rating))
    return ("★" * filled) + ("☆" * (5 - filled))


def _audit_cell(raw: str) -> str:
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return f"<pre>{e(raw[:400])}</pre>"
    message = payload.get("message") or ("Found" if payload.get("found") else "Not found")
    pretty = json.dumps(payload, indent=2)
    return (
        f"<p class='audit-msg'>{e(message)}</p>"
        f"<details><summary>Returned data</summary><pre>{e(pretty[:1600])}</pre></details>"
    )
