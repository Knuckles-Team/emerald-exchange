"""A recorded medulla engine for served-tool tests.

Replies are keyed by client path (``finance.position_size``) or, for the
multi-operation numeric method, ``numeric.evaluate:<op>``. Every call is
recorded so a test can assert what reached the engine and what did not.
"""

from __future__ import annotations

from typing import Any

from scion_sdk.compute import EngineCompute

from emerald_exchange import _engine
from tests.test_insider_equilibrium_action import _Rdf


class _Namespace:
    def __init__(self, engine: RecordedEngine, name: str) -> None:
        self._engine = engine
        self._name = name

    def __getattr__(self, method: str) -> Any:
        if method.startswith("_"):
            raise AttributeError(method)

        def call(**params: Any) -> Any:
            return self._engine.reply(f"{self._name}.{method}", params)

        return call


class RecordedEngine:
    def __init__(self, replies: dict[str, Any]) -> None:
        self.replies = replies
        self.calls: list[tuple[str, dict[str, Any]]] = []
        self.rdf = _Rdf()
        self.numeric = _Namespace(self, "numeric")
        self.finance = _Namespace(self, "finance")

    def reply(self, path: str, params: dict[str, Any]) -> Any:
        key = path
        if path == "numeric.evaluate":
            key = f"numeric.evaluate:{params['op']}"
        self.calls.append((key, params))
        value = self.replies[key]
        if isinstance(value, Exception):
            raise value
        return value

    def paths(self) -> list[str]:
        return [path for path, _ in self.calls]


def install(monkeypatch: Any, replies: dict[str, Any]) -> RecordedEngine:
    engine = RecordedEngine(replies)
    monkeypatch.setattr(_engine, "_COMPUTE_CACHE", EngineCompute(engine))
    return engine


def uninstall(monkeypatch: Any) -> None:
    monkeypatch.setattr(_engine, "_COMPUTE_CACHE", None)
