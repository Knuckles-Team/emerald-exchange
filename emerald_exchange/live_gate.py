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


#: Spec rows that record the owner's approval of the stage ``bounded_autonomous``.
#: Empty today: trading only proposes and a person confirms each order. A plan
#: amendment adds an ID together with its row; no setting does.
AUTONOMY_APPROVAL_ROWS: tuple[str, ...] = ()


def require_stage_approval(stage: str, approval_row: str = "") -> None:
    """Refuse the stage that acts without a person unless the owner approved it on record.

    Raises:
        Refusal: ``OWNER_APPROVAL_MISSING`` for ``bounded_autonomous`` unless
            ``approval_row`` is a listed row.
    """
    if stage == "bounded_autonomous" and approval_row not in AUTONOMY_APPROVAL_ROWS:
        raise Refusal(
            "OWNER_APPROVAL_MISSING",
            "stage bounded_autonomous needs an owner approval on record: a row listed in "
            "AUTONOMY_APPROVAL_ROWS and named in trading.risk_limits.stage_approval",
        )
