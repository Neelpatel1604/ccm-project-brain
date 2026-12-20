from fastapi.testclient import TestClient

from ccm_brain.api import app
from ccm_brain.store import list_feedback
from ccm_brain.tools import submit_feedback


def test_seeded_feedback_is_on_the_board():
    rows = list_feedback()
    ids = {row["id"] for row in rows}
    assert {"FB-001", "FB-002", "FB-003"} <= ids


def test_chat_feedback_lands_on_the_board():
    result = submit_feedback(
        tool="get_open_rfis",
        rating=5,
        comment="Cited overdue RFIs clearly.",
        source="chat",
    )
    entry = result["data"]["entry"]
    assert result["found"] is True
    assert entry["source"] == "chat"
    assert entry["status"] == "new"
    board_ids = {row["id"] for row in list_feedback()}
    assert entry["id"] in board_ids


def test_page_feedback_lands_on_the_same_board():
    client = TestClient(app)
    response = client.post(
        "/feedback",
        data={
            "tool": "summarize_meeting",
            "rating": "4",
            "comment": "Action owners were easy to scan.",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert "Action owners were easy to scan." in response.text
    page = client.get("/feedback")
    assert 'select name="tool"' in page.text
    assert "get_open_rfis" in page.text
    assert "Job cost summary" in page.text
    page_rows = [row for row in list_feedback() if row["source"] == "page"]
    assert any(row["comment"] == "Action owners were easy to scan." for row in page_rows)
