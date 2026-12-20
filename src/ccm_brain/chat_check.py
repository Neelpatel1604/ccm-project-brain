"""Run the V1 chat questions through an MCP client.

This is the protocol check for slice 03. A host such as Cursor or Claude
Desktop uses the same MCP tool calls.
"""

from __future__ import annotations

import json
from typing import Any

from mcp import Client

from ccm_brain.server import mcp

QUESTIONS = [
    {
        "id": "q1",
        "ask": "Which RFIs are overdue and who owes the answer?",
        "tool": "get_open_rfis",
        "args": {"project": "pier-12-tower", "overdue_only": True},
    },
    {
        "id": "q2",
        "ask": "What does the spec say about level 12 slab curing?",
        "tool": "search_project_documents",
        "args": {
            "project": "pier-12-tower",
            "query": "level 12 slab curing",
            "doc_type": "spec",
        },
    },
    {
        "id": "q3",
        "ask": "What is the status of spec section 05 12 00 submittals?",
        "tool": "get_submittal_status",
        "args": {"project": "pier-12-tower", "spec_section": "05 12 00"},
        "note": "Draft RFI waits until slice 04. Submittal status is the fifth read stand-in.",
    },
    {
        "id": "q4",
        "ask": "Summarize yesterday's coordination meeting into action items.",
        "tool": "summarize_meeting",
        "args": {"project": "pier-12-tower", "date": "2026-12-18"},
    },
    {
        "id": "q5",
        "ask": "Which structural deficiencies are still open?",
        "tool": "get_deficiencies",
        "args": {"project": "pier-12-tower", "trade": "structural"},
        "note": "Finance refusal waits until slice 05.",
    },
]


async def run_chat_check() -> dict[str, Any]:
    answers = []
    async with Client(mcp, raise_exceptions=True) as client:
        listed = await client.list_tools()
        tool_names = [tool.name for tool in listed.tools]
        for question in QUESTIONS:
            result = await client.call_tool(question["tool"], question["args"])
            payload = _payload(result)
            answers.append(
                {
                    "id": question["id"],
                    "ask": question["ask"],
                    "tool": question["tool"],
                    "ok": (not result.is_error)
                    and payload.get("found") is True
                    and bool(payload.get("citations")),
                    "citations": payload.get("citations", []),
                    "message": payload.get("message"),
                    "note": question.get("note"),
                }
            )
    return {
        "client": "mcp-python-client",
        "tools": tool_names,
        "passed": all(item["ok"] for item in answers),
        "answers": answers,
    }


def _payload(result: Any) -> dict[str, Any]:
    if result.structured_content:
        return result.structured_content
    if result.content:
        text = getattr(result.content[0], "text", "")
        if text:
            return json.loads(text)
    return {"found": False, "message": "Not found", "citations": []}
