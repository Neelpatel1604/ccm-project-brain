import os

from ccm_brain.tools import get_open_rfis, search_project_documents


def test_jordan_cannot_read_project_tools(monkeypatch):
    monkeypatch.setenv("CCM_DEMO_USER", "jordan.hale")
    rfi = get_open_rfis()
    search = search_project_documents(query="curing")
    assert rfi["found"] is False
    assert rfi["data"]["refused"] is True
    assert search["found"] is False
    assert "Access denied" in search["message"]
    os.environ.pop("CCM_DEMO_USER", None)
