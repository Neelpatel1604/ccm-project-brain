from pathlib import Path

from ccm_brain.demo_run import run_demo

ROOT = Path(__file__).resolve().parents[1]


def test_demo_run_covers_two_minute_beats():
    report = run_demo()
    ids = [beat["id"] for beat in report["beats"]]
    assert ids == [
        "overdue_rfis",
        "spec_excerpt",
        "draft_rfi",
        "meeting_actions",
        "finance_refusal",
        "chat_feedback",
    ]
    assert report["passed"] is True
    assert report["beats"][0]["citations"][0]["system"] == "procore"
    assert report["beats"][1]["citations"][0]["system"] == "sharepoint"
    assert report["beats"][4]["data"]["refused"] is True
    assert report["feedback_count"] >= 1
    assert "total_uses" in report["measurement"]


def test_demo_pack_docs_stay_honest():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    architecture = (ROOT / "docs" / "architecture.md").read_text(encoding="utf-8")
    governance = (ROOT / "docs" / "governance.md").read_text(encoding="utf-8")
    proposal = (ROOT / "docs" / "pilot-proposal.md").read_text(encoding="utf-8")
    video = (ROOT / "docs" / "demo-video.md").read_text(encoding="utf-8")
    plan = (ROOT / "docs" / "pilot-plan.md").read_text(encoding="utf-8")

    assert "architecture diagram" in readme.lower() or "docs/architecture.md" in readme
    assert "SharePoint Graph" in readme or "Microsoft Graph" in readme
    assert "docs/governance.md" in readme
    assert "No CCM data accessed" in readme
    assert "graph TD" in architecture or "flowchart TD" in architecture
    assert "delegated" in architecture.lower()
    assert "jordan.hale" in governance
    assert "does not include a recorded video file" in video
    assert "Blender MCP" in proposal
    assert "2026-" not in plan
    assert "2026-" not in proposal
    blob = "\n".join([readme, architecture, governance, proposal, video, plan]).lower()
    assert "ccm data was accessed" not in blob
    assert "built blender mcp" not in blob
