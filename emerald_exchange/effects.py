"""The declared effect of every served tool, and the question a money tool asks.

The table is ``connector_contracts.EFFECTS``. A destructive tool moves money,
starts trading, lifts a halt or cancels. A write stays in this connector's own
state: the halts, which run at once, and the records. A tool with no entry is
served destructive.
"""

from __future__ import annotations

import asyncio
import functools
import inspect
import json
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any

from fastmcp import Context
from mcp.types import InputRequiredResult
from scion_sdk.mcp.confirmation import confirmation_refusal, ctx_confirm_destructive
from scion_sdk.mcp.destructive import destructive_operation

from emerald_exchange.connector_contracts import EFFECTS

CONFIRMATION_REQUIRED = "CONFIRMATION_REQUIRED"

#: Destructive tools that ask before they act: each moves money, starts
#: trading, changes an open order, lifts a halt or writes a wallet secret.
CONFIRMED = frozenset(
    {
        "emerald_orders_submit",
        "emerald_orders_cancel",
        "emerald_orders_resume",
        "emerald_x402_pay",
        "emerald_strategy_promote",
        "emerald_payments_send",
        "emerald_xrpl_wallet_create",
        "emerald_xrpl_sign",
        "emerald_xrpl_send_xrp",
        "emerald_xrpl_send_rlusd",
        "emerald_xrpl_trust_set",
        "emerald_xrpl_trust_raise",
        "emerald_xrpl_trust_remove",
        "emerald_xrpl_escrow_create",
        "emerald_xrpl_escrow_release",
        "emerald_xrpl_escrow_refuse",
        "emerald_xrpl_offer_create",
        "emerald_xrpl_offer_cancel",
        "emerald_xrpl_amm_swap",
        "wallet_operation_apply",
    }
)

#: One-way stops. Stopping never waits for a plan or an answer; each is a
#: ``write`` in the table.
HALTS = frozenset({"emerald_orders_halt", "emerald_payments_halt", "emerald_xrpl_halt"})

_CONFIRMED_BY_PERSON: ContextVar[bool] = ContextVar(
    "emerald_person_confirmed", default=False
)


def person_confirmed() -> bool:
    """True inside a tool call that passed the confirmation question."""
    return _CONFIRMED_BY_PERSON.get()


@contextmanager
def confirmation() -> Iterator[None]:
    """Mark the enclosed call as confirmed. Only :func:`confirmed` and tests use it."""
    token = _CONFIRMED_BY_PERSON.set(True)
    try:
        yield
    finally:
        _CONFIRMED_BY_PERSON.reset(token)


def annotations_for(name: str) -> dict[str, Any]:
    """The hints of one served tool."""
    effect = EFFECTS.get(name, "destructive")
    read = effect == "read"
    return {
        "title": name.removeprefix("emerald_").replace("_", " ").title(),
        "readOnlyHint": read,
        "destructiveHint": effect == "destructive",
        "idempotentHint": read or name in HALTS,
        "openWorldHint": True,
    }


def _is_preview(arguments: dict[str, Any]) -> bool:
    return (
        arguments.get("execute") is False
        or arguments.get("preview") is True
        or arguments.get("dry_run") is True
    )


def confirmed(name: str, fn: Callable[..., Any]) -> Callable[..., Any]:
    """Serve ``fn`` so that it acts only after the confirmation question.

    A preview asks nothing. No operator setting answers the question.
    """
    signature = inspect.signature(fn)

    @functools.wraps(fn)
    async def served(
        *args: Any, confirm: bool = False, ctx: Context | None = None, **kwargs: Any
    ) -> Any:
        bound = signature.bind(*args, **kwargs)
        bound.apply_defaults()
        arguments = dict(bound.arguments)
        answered = not _is_preview(arguments)
        if answered:
            answer = await ctx_confirm_destructive(
                ctx,
                name,
                confirmation_arguments=arguments,
                explicit_confirm=confirm is True,
            )
            if isinstance(answer, InputRequiredResult):
                return answer
            if answer is not True:
                return json.dumps(
                    {
                        "error": CONFIRMATION_REQUIRED,
                        **confirmation_refusal(ctx, name),
                    }
                )
        token = _CONFIRMED_BY_PERSON.set(answered)
        try:
            if inspect.iscoroutinefunction(fn):
                return await fn(*args, **kwargs)
            result = await asyncio.to_thread(fn, *args, **kwargs)
            return await result if inspect.isawaitable(result) else result
        finally:
            _CONFIRMED_BY_PERSON.reset(token)

    extra = [
        inspect.Parameter(
            "confirm", inspect.Parameter.KEYWORD_ONLY, default=False, annotation=bool
        ),
        inspect.Parameter(
            "ctx",
            inspect.Parameter.KEYWORD_ONLY,
            default=None,
            annotation=Context | None,
        ),
    ]
    served.__signature__ = signature.replace(
        parameters=[*signature.parameters.values(), *extra]
    )
    served.__annotations__ = {
        **getattr(fn, "__annotations__", {}),
        "confirm": bool,
        "ctx": Context | None,
    }
    return destructive_operation(served)


def declared(name: str, fn: Callable[..., Any]) -> Callable[..., Any]:
    """The function to serve for one tool: asking, declared or unchanged."""
    if name in CONFIRMED:
        return confirmed(name, fn)
    if annotations_for(name)["destructiveHint"]:
        return destructive_operation(fn)
    return fn
