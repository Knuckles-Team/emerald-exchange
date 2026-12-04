"""The agentic-wallet skill as a reference: pinned digest, no vendored text."""

from __future__ import annotations

import hashlib
import json
import time
from collections.abc import Callable
from importlib.resources import files
from pathlib import Path
from typing import Any

from emerald_exchange._cfg import Refusal, cfg

_CACHE_BOUNDS = (60, 86400)
Fetch = Callable[[str], str]


def pinned() -> dict[str, str]:
    """``url`` and ``sha256`` from the packaged ``reference.json``."""
    return json.loads(
        files("emerald_exchange.x402").joinpath("reference.json").read_text()
    )


def reference_url() -> str:
    return str(cfg("x402.skill_reference_url", "") or pinned().get("url", ""))


def cache_seconds() -> int:
    value = int(cfg("x402.skill_cache_s", 3600))
    return min(max(value, _CACHE_BOUNDS[0]), _CACHE_BOUNDS[1])


def cache_path() -> Path:
    return (
        Path(str(cfg("x402.skill_cache_dir", "") or "/var/tmp"))
        / "emerald-x402-skill.json"
    )


def governed_fetch(url: str) -> str:
    from scion_sdk.source_connectors.http_safety import safe_get_text

    return safe_get_text(url)


def _fetch(url: str, fetch: Fetch) -> str:
    try:
        return fetch(url)
    except Exception:
        raise Refusal("X402_SKILL_UNREACHABLE") from None


def resolve_skill(
    fetch: Fetch = governed_fetch, now: Callable[[], float] = time.time
) -> str:
    """The upstream skill text, cached for ``x402.skill_cache_s`` seconds."""
    url = reference_url()
    if not url:
        raise Refusal("X402_SKILL_REFERENCE_UNSET")
    path = cache_path()
    try:
        cached = json.loads(path.read_text())
        if cached["url"] == url and now() - cached["at"] < cache_seconds():
            return str(cached["text"])
    except (OSError, ValueError, KeyError):
        pass
    text = _fetch(url, fetch)
    try:
        path.write_text(json.dumps({"url": url, "at": now(), "text": text}))
    except OSError:
        pass
    return text


def check_reference_drift(fetch: Fetch = governed_fetch) -> dict[str, Any]:
    """Whether the live content differs from the digest pinned at the last review."""
    url = reference_url()
    if not url:
        raise Refusal("X402_SKILL_REFERENCE_UNSET")
    live = hashlib.sha256(_fetch(url, fetch).encode()).hexdigest()
    expected = pinned().get("sha256", "")
    return {
        "drift": live != expected,
        "pinned_sha256": expected,
        "live_sha256": live,
        "url": url,
    }
