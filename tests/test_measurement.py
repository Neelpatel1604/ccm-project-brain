from fastapi.testclient import TestClient

from ccm_brain.api import app
from ccm_brain.measurement import snapshot
from ccm_brain.tools import get_open_rfis, search_project_documents, submit_feedback


def test_dashboard_counts_tool_uses_and_ratings():
    before = snapshot()["total_uses"]
    get_open_rfis(overdue_only=True)
    search_project_documents(query="level 12 slab curing", doc_type="spec")
    submit_feedback(tool="get_open_rfis", rating=5, comment="Clear overdue list.")
    after = snapshot()
    assert after["total_uses"] >= before + 3
    rfi = next(item for item in after["tools"] if item["tool"] == "get_open_rfis")
    assert rfi["uses"] >= 1
    assert rfi["time_saved_minutes_estimate"] >= 7
    assert rfi["average_rating"] is not None
    assert "estimate" in after["honesty"].lower()


def test_measurement_page_moves_after_demo_questions():
    client = TestClient(app)
    empty = client.get("/measurement")
    assert empty.status_code == 200
    get_open_rfis(overdue_only=True)
    page = client.get("/measurement")
    payload = client.get("/tools/measurement").json()
    assert page.status_code == 200
    assert "Measurement dashboard" in page.text
    assert "synthetic demo numbers" in page.text.lower()
    assert payload["total_uses"] >= 1
    assert "get_open_rfis" in page.text
