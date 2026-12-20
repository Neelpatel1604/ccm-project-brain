from ccm_brain.tools import (
    get_deficiencies,
    get_open_rfis,
    get_submittal_status,
    search_project_documents,
    summarize_meeting,
)


def test_overdue_rfis_cite_procore():
    result = get_open_rfis(overdue_only=True)
    numbers = [row["number"] for row in result["data"]["rfis"]]
    assert result["found"] is True
    assert numbers == ["RFI-014", "RFI-018"]
    assert result["citations"][0]["system"] == "procore"
    assert "Samira Patel" in result["data"]["rfis"][0]["ball_in_court"]


def test_search_level_12_curing_cites_spec():
    result = search_project_documents(query="level 12 slab curing", doc_type="spec")
    paths = [item["path"] for item in result["citations"]]
    assert result["found"] is True
    assert any(path.endswith("03-30-00-cast-in-place-concrete.md") for path in paths)
    excerpt = " ".join(hit["excerpt"] for hit in result["data"]["matches"])
    assert "7 days" in excerpt


def test_submittal_status_for_steel_spec():
    result = get_submittal_status(spec_section="05 12 00")
    assert result["found"] is True
    assert result["data"]["submittals"][0]["number"] == "SUB-031"
    assert result["citations"][0]["system"] == "procore"


def test_open_structural_deficiencies():
    result = get_deficiencies(trade="structural")
    ids = [row["id"] for row in result["data"]["deficiencies"]]
    assert result["found"] is True
    assert ids == ["DEF-044"]
    assert result["citations"][0]["system"] == "sharepoint"


def test_meeting_summary_has_owners_and_dates():
    result = summarize_meeting(date="2026-12-18")
    actions = result["data"]["action_items"]
    assert result["found"] is True
    assert len(actions) == 5
    assert actions[0]["owner"] == "Samira Patel"
    assert actions[0]["due"] == "2026-12-22"
    assert result["citations"][0]["path"].endswith("2026-12-18-coordination.md")


def test_missing_query_is_not_found():
    result = search_project_documents(query="does-not-exist-xyz")
    assert result["found"] is False
    assert result["message"] == "Not found"


def test_unknown_project_is_not_found():
    result = get_open_rfis(project="not-a-real-project")
    assert result["found"] is False
    assert result["message"] == "Not found"
