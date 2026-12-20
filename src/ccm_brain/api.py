from fastapi import FastAPI, Form, Query
from fastapi.responses import HTMLResponse, RedirectResponse

from ccm_brain import tools
from ccm_brain.measurement import snapshot
from ccm_brain.store import feedback_by_status, list_audit, list_drafts

app = FastAPI(
    title="CCM Project Brain",
    description="Local FastAPI wrapper for the synthetic MCP tools.",
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "honesty": "Synthetic data only. No CCM data accessed."}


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
    return """
    <html><body>
      <h1>Daily report form mock</h1>
      <p>Power Apps design mock for V1. This is not a shipped Power Apps app.</p>
      <form>
        <p><label>Project <input value="Pier 12 Tower" readonly></label></p>
        <p><label>Date <input value="2026-12-19" readonly></label></p>
        <p><label>Weather <input placeholder="Clear, 2 C"></label></p>
        <p><label>Work completed <textarea rows="3" cols="40"></textarea></label></p>
        <p><label>Labour on site <input></label></p>
        <p><label>Photos <input type="file"></label></p>
        <p><label>Notes <textarea rows="3" cols="40"></textarea></label></p>
        <p><button type="button">Save draft for supervisor approval</button></p>
      </form>
    </body></html>
    """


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
            <article>
              <h2>{draft['id']} - {draft['status']}</h2>
              <p>{draft['question']}</p>
              <p>Discipline: {draft['discipline']} | Asked by: {draft['created_by']}</p>
              <form method="post" action="/drafts/{draft['id']}/review">
                <input type="hidden" name="decision" value="approve">
                <button type="submit">Approve locally</button>
              </form>
              <form method="post" action="/drafts/{draft['id']}/review">
                <input type="hidden" name="decision" value="reject">
                <button type="submit">Reject</button>
              </form>
              <form method="post" action="/drafts/{draft['id']}/review">
                <input type="hidden" name="decision" value="edit">
                <input name="question" value="{draft['question']}">
                <button type="submit">Save edit</button>
              </form>
            </article>
            """
        )
    body = "".join(items) or "<p>No drafts yet.</p>"
    return f"""
    <html><body>
      <h1>RFI drafts</h1>
      <p>Approval is local only. Nothing is submitted to Procore or CCM.</p>
      {body}
      <p><a href="/audit">Audit log</a></p>
    </body></html>
    """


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
            f"<td>{row['timestamp']}</td>"
            f"<td>{row['asked_by']}</td>"
            f"<td>{row['tool']}</td>"
            f"<td><pre>{row['data_returned'][:400]}</pre></td>"
            "</tr>"
        )
    body = "".join(items) or "<tr><td colspan='4'>No audit rows yet.</td></tr>"
    return f"""
    <html><body>
      <h1>Audit log</h1>
      <p>Who asked, which tool, what came back, timestamp.</p>
      <table border="1" cellpadding="6">
        <tr><th>Timestamp</th><th>Who</th><th>Tool</th><th>Data returned</th></tr>
        {body}
      </table>
      <p><a href="/drafts">Drafts</a> | <a href="/feedback">Feedback board</a></p>
    </body></html>
    """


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
        for entry in columns.get(key, []):
            cards.append(
                "<article>"
                f"<strong>{entry['id']}</strong> {entry['tool']}<br>"
                f"Rating: {entry['rating']}<br>"
                f"{entry['comment']}<br>"
                f"{entry['submitted_by']} via {entry['source']} on {entry['date']}"
                "</article>"
            )
        rendered.append(
            f"<section><h2>{title}</h2>{''.join(cards) or '<p>None</p>'}</section>"
        )
    return f"""
    <html><body>
      <h1>Feedback board</h1>
      <p>Submit from this page or from chat. Both land here.</p>
      <form method="post" action="/feedback">
        <label>Tool <input name="tool" required></label>
        <label>Rating <input name="rating" type="number" min="1" max="5" required></label>
        <label>Comment <input name="comment" required></label>
        <button type="submit">Submit feedback</button>
      </form>
      <div style="display:flex; gap:16px; align-items:flex-start;">
        {''.join(rendered)}
      </div>
      <p><a href="/audit">Audit log</a> | <a href="/measurement">Measurement</a></p>
    </body></html>
    """


@app.get("/measurement", response_class=HTMLResponse)
def measurement_page() -> str:
    data = snapshot()
    rows = []
    for tool in data["tools"]:
        rows.append(
            "<tr>"
            f"<td>{tool['tool']}</td>"
            f"<td>{tool['uses']}</td>"
            f"<td>{tool['unique_users']}</td>"
            f"<td>{tool['manual_baseline_minutes']}</td>"
            f"<td>{tool['tool_estimate_minutes']}</td>"
            f"<td>{tool['time_saved_minutes_estimate']}</td>"
            f"<td>{tool['average_rating']}</td>"
            "</tr>"
        )
    body = "".join(rows) or "<tr><td colspan='7'>No tool uses yet.</td></tr>"
    return f"""
    <html><body>
      <h1>Measurement dashboard</h1>
      <p>{data['honesty']}</p>
      <p>Total uses: {data['total_uses']}. Estimated time saved: {data['total_time_saved_minutes_estimate']} minutes.</p>
      <table border="1" cellpadding="6">
        <tr>
          <th>Tool</th><th>Uses</th><th>Unique users</th>
          <th>Manual baseline (min)</th><th>Tool estimate (min)</th>
          <th>Time saved estimate (min)</th><th>Average rating</th>
        </tr>
        {body}
      </table>
      <p><a href="/feedback">Feedback board</a> | <a href="/audit">Audit log</a></p>
    </body></html>
    """


@app.post("/feedback")
def feedback_submit(
    tool: str = Form(...),
    rating: int = Form(...),
    comment: str = Form(...),
) -> RedirectResponse:
    tools.submit_feedback(tool=tool, rating=rating, comment=comment, source="page")
    return RedirectResponse("/feedback", status_code=303)
