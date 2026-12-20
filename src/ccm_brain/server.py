from mcp.server import MCPServer

from ccm_brain import tools

mcp = MCPServer(
    "ccm-project-brain",
    instructions=(
        "Synthetic CCM Project Brain demo. Cite sources. "
        "If a record is missing, say not found. Do not guess. "
        "No CCM data is connected."
    ),
)


@mcp.tool()
def search_project_documents(
    query: str,
    project: str = "pier-12-tower",
    doc_type: str | None = None,
) -> dict:
    """Search specs, contracts, permits, and drawings. Returns excerpts and source citations."""
    return tools.search_project_documents(project=project, query=query, doc_type=doc_type)


@mcp.tool()
def get_open_rfis(
    project: str = "pier-12-tower",
    overdue_only: bool = False,
) -> dict:
    """List open RFIs from Procore, the source of truth. Optional overdue filter."""
    return tools.get_open_rfis(project=project, overdue_only=overdue_only)


@mcp.tool()
def get_submittal_status(
    project: str = "pier-12-tower",
    spec_section: str | None = None,
) -> dict:
    """Return submittal status and aging from Procore. Optional spec section filter."""
    return tools.get_submittal_status(project=project, spec_section=spec_section)


@mcp.tool()
def get_deficiencies(
    project: str = "pier-12-tower",
    trade: str | None = None,
) -> dict:
    """List open deficiencies from the SharePoint log. Optional trade filter."""
    return tools.get_deficiencies(project=project, trade=trade)


@mcp.tool()
def summarize_meeting(
    project: str = "pier-12-tower",
    date: str = "2026-12-18",
) -> dict:
    """Turn a meeting transcript into decisions and action items with owners and due dates."""
    return tools.summarize_meeting(project=project, date=date)


@mcp.tool()
def draft_rfi(
    question: str,
    discipline: str,
    project: str = "pier-12-tower",
) -> dict:
    """Create a draft RFI only. A human must approve, edit, or reject it. Nothing is submitted live."""
    return tools.draft_rfi(project=project, question=question, discipline=discipline)


@mcp.tool()
def submit_feedback(tool: str, rating: int, comment: str) -> dict:
    """Submit feedback on a tool. The row lands on the same board as the web form."""
    return tools.submit_feedback(tool=tool, rating=rating, comment=comment, source="chat")


@mcp.tool()
def trigger_flow(flow_name: str, project: str = "pier-12-tower") -> dict:
    """Run an allowlisted Power Automate flow stub. Unknown flow names are refused."""
    return tools.trigger_flow(flow_name=flow_name, project=project)


@mcp.tool()
def get_job_cost_summary(project: str = "pier-12-tower") -> dict:
    """Restricted finance tool. Refuses non-approved users and never returns raw rows."""
    return tools.get_job_cost_summary(project=project)


def run() -> None:
    mcp.run()
