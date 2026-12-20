from typing import Any

from ccm_brain.graph.settings import honesty_text


def citation(system: str, path: str, record: str | None = None) -> dict[str, str]:
    item = {"system": system, "path": path.replace("\\", "/")}
    if record:
        item["record"] = record
    return item


def tool_result(
    *,
    found: bool,
    data: Any = None,
    citations: list[dict[str, str]] | None = None,
    message: str | None = None,
) -> dict[str, Any]:
    return {
        "found": found,
        "message": message or ("Not found" if not found else "OK"),
        "data": data,
        "citations": citations or [],
        "honesty": honesty_text(),
    }
