"""Shared document search helpers for local and Graph SharePoint sources."""

from __future__ import annotations

from typing import Any

DOC_LIBRARIES = ("Specs", "Contracts", "Permits", "Drawings")


def graph_list(
    items: list[dict[str, Any]],
    *,
    simulated: bool,
    context: str,
) -> dict[str, Any]:
    return {
        "@odata.context": context,
        "value": items,
        "simulated": simulated,
    }


def front_matter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    meta: dict[str, str] = {}
    for line in parts[1].splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        meta[key.strip()] = value.strip().strip('"')
    return meta


def excerpt(text: str, needle: str, radius: int = 280) -> str:
    body = text.split("---", 2)[-1].strip()
    if not needle:
        return body[:radius]
    lower = body.lower()
    index = lower.find(needle)
    if index < 0:
        return body[:radius]
    start = max(0, index - 80)
    end = min(len(body), index + radius)
    return body[start:end].strip()


def search_files(
    files: list[dict[str, Any]],
    query: str,
    doc_type: str | None = None,
) -> list[dict[str, Any]]:
    tokens = [part for part in query.strip().lower().split() if part]
    wanted = (doc_type or "").strip().lower() or None
    hits: list[dict[str, Any]] = []
    for item in files:
        library = item["library"]
        if library not in DOC_LIBRARIES:
            continue
        text = item["text"]
        meta = front_matter(text)
        current_type = (meta.get("doc_type") or library[:-1]).lower()
        haystack = text.lower()
        if wanted and wanted not in {current_type, library.lower()}:
            continue
        if tokens and not all(token in haystack for token in tokens):
            continue
        hits.append(
            {
                "id": item["id"],
                "name": item["name"],
                "doc_type": current_type,
                "library": library,
                "excerpt": excerpt(text, tokens[0] if tokens else ""),
                "path": item["path"],
                "webUrl": item["webUrl"],
            }
        )
    return hits


def open_deficiencies(
    payload: dict[str, Any],
    path: str,
    trade: str | None = None,
) -> list[dict[str, Any]]:
    rows = []
    wanted = (trade or "").strip().lower() or None
    for item in payload.get("deficiencies", []):
        if item.get("status") != "open":
            continue
        if wanted and item.get("trade", "").lower() != wanted:
            continue
        row = dict(item)
        row["path"] = path
        rows.append(row)
    return rows


def match_meeting(
    files: list[dict[str, Any]],
    date: str,
) -> dict[str, Any] | None:
    wanted = date.strip()
    for item in files:
        meta = front_matter(item["text"])
        name = item["name"]
        if meta.get("date") == wanted or name.startswith(wanted):
            return {
                "path": item["path"],
                "date": meta.get("date", wanted),
                "title": meta.get("title", name),
                "text": item["text"],
                "webUrl": item["webUrl"],
            }
    return None
