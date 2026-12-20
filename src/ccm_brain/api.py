from fastapi import FastAPI, Query

from ccm_brain import tools

app = FastAPI(
    title="CCM Project Brain",
    description="Local FastAPI wrapper for the synthetic MCP read tools.",
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "honesty": "Synthetic data only. No CCM data accessed."}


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
