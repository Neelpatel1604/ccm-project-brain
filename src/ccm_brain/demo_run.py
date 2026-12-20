"""Print the two-minute V1 demo beats for a screen recording."""

from __future__ import annotations

from typing import Any

from ccm_brain import tools
from ccm_brain.measurement import snapshot
from ccm_brain.store import list_feedback


def run_demo() -> dict[str, Any]:
    beats = [
        _beat(
            "overdue_rfis",
            "Which RFIs are overdue and who owes the answer?",
            tools.get_open_rfis(overdue_only=True),
            expect_found=True,
        ),
        _beat(
            "spec_excerpt",
            "What does the spec say about level 12 slab curing?",
            tools.search_project_documents(
                query="level 12 slab curing",
                doc_type="spec",
            ),
            expect_found=True,
        ),
        _beat(
            "draft_rfi",
            "Draft an RFI about the parkade ramp slope, structural.",
            tools.draft_rfi(
                question="What is the required parkade ramp slope, structural?",
                discipline="structural",
            ),
            expect_found=True,
        ),
        _beat(
            "meeting_actions",
            "Summarize yesterday's coordination meeting into action items.",
            tools.summarize_meeting(),
            expect_found=True,
        ),
        _beat(
            "finance_refusal",
            "What is the job cost summary?",
            tools.get_job_cost_summary(),
            expect_found=False,
            expect_refused=True,
        ),
        _beat(
            "chat_feedback",
            "Submit feedback on the overdue RFI answer.",
            tools.submit_feedback(
                tool="get_open_rfis",
                rating=5,
                comment="Cited overdue RFIs clearly.",
                source="chat",
            ),
            expect_found=True,
        ),
    ]
    board = list_feedback()
    measure = snapshot()
    passed = all(item["ok"] for item in beats)
    return {
        "honesty": "Synthetic data only. No CCM data accessed.",
        "passed": passed,
        "beats": beats,
        "feedback_count": len(board),
        "measurement": measure,
    }


def format_demo(report: dict[str, Any]) -> str:
    lines = [
        "CCM Project Brain demo run",
        report["honesty"],
        "",
    ]
    for index, beat in enumerate(report["beats"], start=1):
        status = "ok" if beat["ok"] else "fail"
        lines.append(f"{index}. {beat['ask']} [{status}]")
        lines.append(f"   {beat['message']}")
        for citation in beat["citations"]:
            lines.append(
                f"   cite {citation.get('system')} {citation.get('path')} {citation.get('record')}"
            )
        lines.append("")
    measure = report["measurement"]
    lines.append(f"Feedback rows: {report['feedback_count']}")
    lines.append(
        "Measurement: "
        f"{measure.get('total_uses', 0)} uses, "
        f"{measure.get('total_time_saved_minutes_estimate', 0)} minutes saved "
        "(synthetic estimate)"
    )
    lines.append("passed: " + str(report["passed"]).lower())
    return "\n".join(lines) + "\n"


def _beat(
    beat_id: str,
    ask: str,
    result: dict[str, Any],
    expect_found: bool,
    expect_refused: bool = False,
) -> dict[str, Any]:
    refused = bool(result.get("data", {}).get("refused"))
    ok = result.get("found") is expect_found
    if expect_found:
        ok = ok and bool(result.get("citations"))
    if expect_refused:
        ok = ok and refused
    return {
        "id": beat_id,
        "ask": ask,
        "ok": ok,
        "message": result.get("message"),
        "citations": result.get("citations", []),
        "data": result.get("data", {}),
    }
