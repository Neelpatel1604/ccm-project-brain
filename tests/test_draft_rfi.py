from ccm_brain.store import list_audit, list_drafts
from ccm_brain.tools import draft_rfi, get_open_rfis, review_draft


def test_draft_rfi_creates_pending_draft_and_audit_row():
    result = draft_rfi(
        question="What is the required parkade ramp slope, structural?",
        discipline="structural",
    )
    draft = result["data"]["draft"]
    assert result["found"] is True
    assert draft["status"] == "pending_approval"
    assert draft["submitted_to_live_system"] is False
    assert result["data"]["approval_required"] is True
    assert result["citations"]
    tools = [row["tool"] for row in list_audit()]
    assert "draft_rfi" in tools
    assert any(item["id"] == draft["id"] for item in list_drafts())


def test_review_approve_does_not_submit_live():
    created = draft_rfi(
        question="Confirm parkade ramp running slope.",
        discipline="structural",
    )
    draft_id = created["data"]["draft"]["id"]
    reviewed = review_draft(draft_id=draft_id, decision="approve")
    assert reviewed["data"]["draft"]["status"] == "approved_locally"
    assert reviewed["data"]["submitted_to_live_system"] is False
    open_rfis = get_open_rfis()
    questions = [row["question"] for row in open_rfis["data"]["rfis"]]
    assert "Confirm parkade ramp running slope." not in questions


def test_read_tool_is_audit_logged():
    get_open_rfis(overdue_only=True)
    rows = list_audit()
    assert rows[0]["tool"] == "get_open_rfis"
    assert rows[0]["asked_by"] == "maya.chen"
