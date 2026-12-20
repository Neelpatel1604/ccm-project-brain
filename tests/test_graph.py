from ccm_brain.connectors.factory import sharepoint_connector
from ccm_brain.connectors.graph_drive import GraphSharePointConnector
from ccm_brain.connectors.sharepoint import SharePointConnector
from ccm_brain.tools import search_project_documents


SPEC = """---
doc_type: spec
---

# 03 30 00 Cast-in-Place Concrete

## Curing

Cure the Level 12 elevated slab by keeping the surface continuously moist for 7 days after placement.
"""

MEETING = """---
date: 2026-12-18
title: Coordination
---

## Decisions

- Keep the parkade ramp review open.
"""

DEFICIENCIES = """
{
  "deficiencies": [
    {"id": "DEF-044", "trade": "structural", "status": "open", "title": "Rebar cover"}
  ]
}
"""


class FakeGraphClient:
    def __init__(self) -> None:
        self.files = {
            "CCM-Project-Brain/pier-12-tower/sharepoint/Specs/03-30-00-cast-in-place-concrete.md": SPEC,
            "CCM-Project-Brain/pier-12-tower/sharepoint/Lists/deficiency-log.json": DEFICIENCIES,
            "CCM-Project-Brain/pier-12-tower/meetings/2026-12-18-coordination.md": MEETING,
        }

    def drive_base(self) -> str:
        return "/me/drive"

    def get_json(self, path: str) -> dict:
        prefix = "/me/drive/root:/"
        suffix = ":/children"
        if path.startswith(prefix) and path.endswith(suffix):
            folder = path[len(prefix) : -len(suffix)]
            children = {}
            for file_path in self.files:
                if not file_path.startswith(folder + "/"):
                    continue
                rest = file_path[len(folder) + 1 :]
                name = rest.split("/", 1)[0]
                child_path = f"{folder}/{name}"
                if "/" in rest:
                    children[name] = {"name": name, "folder": {}, "id": child_path}
                else:
                    children[name] = {
                        "name": name,
                        "id": file_path,
                        "webUrl": f"https://onedrive.example/{file_path}",
                    }
            return {"value": list(children.values())}
        if path.startswith(prefix):
            file_path = path[len(prefix) :]
            if file_path in self.files:
                return {
                    "name": file_path.rsplit("/", 1)[-1],
                    "id": file_path,
                    "webUrl": f"https://onedrive.example/{file_path}",
                }
        raise AssertionError(path)

    def get_text(self, path: str) -> str:
        item_id = path.split("/items/")[1].split("/content")[0]
        return self.files[item_id]


def test_default_connector_stays_local():
    assert isinstance(sharepoint_connector(), SharePointConnector)


def test_graph_connector_reads_drive_files():
    connector = GraphSharePointConnector(client=FakeGraphClient())
    hits = connector.search_documents("pier-12-tower", "level 12 slab curing", "spec")
    assert hits["simulated"] is False
    assert hits["value"][0]["name"] == "03-30-00-cast-in-place-concrete.md"
    assert "7 days" in hits["value"][0]["excerpt"]

    deficiencies = connector.get_deficiencies("pier-12-tower", trade="structural")
    assert deficiencies["value"][0]["id"] == "DEF-044"

    meeting = connector.get_meeting("pier-12-tower", "2026-12-18")
    assert meeting is not None
    assert meeting["date"] == "2026-12-18"


def test_graph_mode_without_sign_in_does_not_fall_back(monkeypatch):
    monkeypatch.setenv("CCM_CONNECTOR", "graph")
    monkeypatch.delenv("AZURE_CLIENT_ID", raising=False)
    result = search_project_documents(query="level 12 slab curing", doc_type="spec")
    assert result["found"] is False
    assert result["data"]["graph_error"] is True
    assert "Microsoft Graph" in result["message"]
