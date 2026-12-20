from fastapi.testclient import TestClient

from ccm_brain.api import app
from ccm_brain.tools import trigger_flow


def test_allowlisted_sla_flow_returns_overdue_reminders():
    result = trigger_flow("rfi_sla_reminder")
    rfis = [row["rfi"] for row in result["data"]["reminders"]]
    assert result["found"] is True
    assert result["data"]["simulated"] is True
    assert rfis == ["RFI-014", "RFI-018"]
    assert "No email was sent" in result["message"]
    assert result["citations"][0]["system"] == "procore"


def test_unknown_flow_is_refused():
    result = trigger_flow("delete_all_projects")
    assert result["found"] is False
    assert result["data"]["refused"] is True
    assert "allowlisted" in result["message"].lower()


def test_daily_report_mock_page_loads():
    client = TestClient(app)
    page = client.get("/power-apps/daily-report")
    assert page.status_code == 200
    assert "Power Apps design mock" in page.text
    assert "not a shipped Power Apps app" in page.text
