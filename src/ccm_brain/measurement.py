from __future__ import annotations

from collections import defaultdict
from typing import Any

from ccm_brain.store import list_audit, list_feedback

# Stated manual baselines for the synthetic demo. Not measured CCM times.
BASELINES_MINUTES = {
    "search_project_documents": {"manual": 12, "tool": 1},
    "get_open_rfis": {"manual": 8, "tool": 1},
    "get_submittal_status": {"manual": 10, "tool": 1},
    "get_deficiencies": {"manual": 8, "tool": 1},
    "summarize_meeting": {"manual": 20, "tool": 2},
    "draft_rfi": {"manual": 15, "tool": 3},
    "submit_feedback": {"manual": 2, "tool": 1},
}


def snapshot() -> dict[str, Any]:
    uses: dict[str, int] = defaultdict(int)
    users: dict[str, set[str]] = defaultdict(set)
    for row in list_audit(limit=10000):
        uses[row["tool"]] += 1
        users[row["tool"]].add(row["asked_by"])

    ratings: dict[str, list[int]] = defaultdict(list)
    for entry in list_feedback():
        ratings[entry["tool"]].append(int(entry["rating"]))

    tools = []
    total_uses = 0
    total_saved = 0
    names = sorted(set(uses) | set(BASELINES_MINUTES) | set(ratings))
    for name in names:
        count = uses.get(name, 0)
        baseline = BASELINES_MINUTES.get(name)
        saved = 0
        if baseline:
            saved = count * max(0, baseline["manual"] - baseline["tool"])
        tool_ratings = ratings.get(name, [])
        avg_rating = round(sum(tool_ratings) / len(tool_ratings), 2) if tool_ratings else None
        tools.append(
            {
                "tool": name,
                "uses": count,
                "unique_users": len(users.get(name, set())),
                "manual_baseline_minutes": baseline["manual"] if baseline else None,
                "tool_estimate_minutes": baseline["tool"] if baseline else None,
                "time_saved_minutes_estimate": saved,
                "average_rating": avg_rating,
                "rating_count": len(tool_ratings),
            }
        )
        total_uses += count
        total_saved += saved

    return {
        "honesty": "Synthetic demo numbers. Time saved is an estimate against a stated manual baseline, not a CCM measurement.",
        "total_uses": total_uses,
        "total_time_saved_minutes_estimate": total_saved,
        "tools": tools,
    }
