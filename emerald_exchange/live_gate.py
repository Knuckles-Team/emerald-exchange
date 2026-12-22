"""Live trading and live payments are closed.

A live order or payment needs proof that a person approved exactly this call.
This connector cannot verify such a proof, so it refuses every one. No setting,
stage or argument opens it. Paper stays usable.
"""

from __future__ import annotations

from emerald_exchange._cfg import Refusal

LIVE_CLOSED = "LIVE_CLOSED"
LIVE_CLOSED_REASON = (
    f"{LIVE_CLOSED}: live orders and payments are refused; paper stays usable"
)


def require_paper(mode: object) -> None:
    """Refuse ``LIVE_CLOSED`` unless ``mode`` is paper."""
    if str(mode) != "paper":
        raise Refusal(LIVE_CLOSED)
