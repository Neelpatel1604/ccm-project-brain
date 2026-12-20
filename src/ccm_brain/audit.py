from __future__ import annotations

from functools import wraps
from typing import Any, Callable

from ccm_brain.auth import get_user
from ccm_brain.store import log_audit


def audited(tool_name: str) -> Callable:
    def decorator(fn: Callable) -> Callable:
        @wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> dict[str, Any]:
            result = fn(*args, **kwargs)
            try:
                user = get_user()
                asked_by = user["id"]
            except Exception:
                asked_by = "unknown"
            log_audit(
                asked_by=asked_by,
                tool=tool_name,
                arguments={"args": args, "kwargs": kwargs},
                data_returned=result,
            )
            return result

        return wrapper

    return decorator
