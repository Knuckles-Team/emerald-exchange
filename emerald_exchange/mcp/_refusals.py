"""Wrap a tool so a closed refusal becomes its JSON payload, never a traceback."""

from __future__ import annotations

import json
from collections.abc import Callable
from functools import wraps
from typing import Any

from emerald_exchange._cfg import Refusal, refusal_payload


def json_tool(fn: Callable[..., Any]) -> Callable[..., str]:
    """Serve ``fn``'s result as JSON; a :class:`Refusal` becomes ``{"error": code}``."""

    @wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> str:
        try:
            return json.dumps(fn(*args, **kwargs), default=str)
        except Refusal as exc:
            return json.dumps(refusal_payload(exc))

    wrapper.__annotations__ = {**getattr(fn, "__annotations__", {}), "return": str}
    return wrapper
