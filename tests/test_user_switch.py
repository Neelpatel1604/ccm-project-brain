from fastapi.testclient import TestClient

from ccm_brain.api import app


def test_top_bar_can_switch_demo_user():
    client = TestClient(app)
    home = client.get("/")
    assert home.status_code == 200
    assert "maya.chen" in home.text
    assert "RFI-014" in home.text

    switched = client.post(
        "/session/user",
        data={"user_id": "jordan.hale", "next": "/"},
        follow_redirects=True,
    )
    assert switched.status_code == 200
    assert "jordan.hale" in switched.text
    assert "Access denied" in switched.text
    assert "RFI-014" not in switched.text
