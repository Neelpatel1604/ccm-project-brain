import json

from ccm_brain.store import list_audit
from ccm_brain.tools import get_job_cost_summary

LEAKS = ("84200000", "61150000", "22840000", "Northline Concrete", "INV-1044")


def _assert_refused(result: dict) -> None:
    blob = json.dumps(result)
    assert result["found"] is False
    assert result["data"]["refused"] is True
    assert "restricted" in result["message"].lower()
    assert "not approved" in result["message"].lower()
    for leak in LEAKS:
        assert leak not in blob


def test_maya_is_refused_finance_summary():
    _assert_refused(get_job_cost_summary())


def test_jordan_is_refused_finance_summary(monkeypatch):
    monkeypatch.setenv("CCM_DEMO_USER", "jordan.hale")
    _assert_refused(get_job_cost_summary())


def test_finance_refusal_is_audit_logged():
    get_job_cost_summary()
    row = list_audit()[0]
    assert row["tool"] == "get_job_cost_summary"
    assert "refused" in row["data_returned"]
    for leak in LEAKS:
        assert leak not in row["data_returned"]
