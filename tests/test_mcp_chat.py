import json

import pytest
from mcp import Client

from ccm_brain.chat_check import QUESTIONS, run_chat_check
from ccm_brain.server import mcp


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
async def test_mcp_client_lists_read_tools():
    async with Client(mcp, raise_exceptions=True) as client:
        listed = await client.list_tools()
        names = {tool.name for tool in listed.tools}
    assert names == {
        "search_project_documents",
        "get_open_rfis",
        "get_submittal_status",
        "get_deficiencies",
        "summarize_meeting",
        "draft_rfi",
        "get_job_cost_summary",
        "submit_feedback",
        "trigger_flow",
    }


@pytest.mark.anyio
async def test_mcp_client_answers_five_chat_questions_with_citations():
    report = await run_chat_check()
    assert report["passed"] is True
    assert len(report["answers"]) == 5
    for answer in report["answers"]:
        assert answer["citations"], answer["id"]


@pytest.mark.anyio
async def test_overdue_rfi_question_cites_procore():
    question = QUESTIONS[0]
    async with Client(mcp, raise_exceptions=True) as client:
        result = await client.call_tool(question["tool"], question["args"])
    payload = json.loads(result.content[0].text)
    numbers = [row["number"] for row in payload["data"]["rfis"]]
    assert numbers == ["RFI-014", "RFI-018"]
    assert payload["citations"][0]["system"] == "procore"
