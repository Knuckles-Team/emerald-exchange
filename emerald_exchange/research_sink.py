"""The research record sink seam (CONCEPT:EX-AHE.harness.ee-13).

``emerald_debate`` and ``emerald_journal`` write finance research records
through :class:`scion_sdk.finance.research_records.ResearchRecordSink`, which
sends them down the SDK governed write-back path to medulla. The sink needs a
connected governed write path, so the process wires one with
:func:`configure_sink`; until it does, a record tool refuses with
``engine_unavailable`` and nothing is written. The tools never fuse or score:
they send the source text and the component scores they were given.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

_FACTORY: Callable[[], Any] | None = None


def configure_sink(factory: Callable[[], Any] | None) -> None:
    """Install (or clear, with ``None``) the factory that builds the sink."""
    global _FACTORY
    _FACTORY = factory


def get_sink() -> Any | None:
    """The configured sink, or ``None`` when no governed write path is wired."""
    return None if _FACTORY is None else _FACTORY()


def refusal_payload(exc: BaseException) -> dict[str, Any]:
    """A stable refusal payload for a sink or validation failure."""
    from emerald_exchange._engine import refusal_code

    code = refusal_code(exc)
    if code is None and isinstance(exc, ValueError):
        code = "INVALID_REQUEST"
    return {"error": code or type(exc).__name__}
