"""The x402 request model. The 402 requirement and the proof are the SDK types."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Literal
from urllib.parse import urlparse

from pydantic import BaseModel, ConfigDict, field_validator
from scion_sdk.payments import PaymentChallenge, PaymentProof

from emerald_exchange._cfg import Refusal

__all__ = ["PaymentChallenge", "PaymentProof", "X402Request"]


class X402Request(BaseModel):
    """One purchase: the resource, the method and the most the caller will pay."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    resource: str
    method: Literal["GET", "POST"] = "GET"
    max_amount: str
    currency: str = "RLUSD"
    chain: str = "xrpl"

    @field_validator("resource")
    @classmethod
    def _https(cls, value: str) -> str:
        parsed = urlparse(value)
        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError("X402_URL_INVALID")
        return value

    @field_validator("max_amount")
    @classmethod
    def _amount(cls, value: str) -> str:
        try:
            amount = Decimal(value)
        except InvalidOperation:
            raise ValueError("X402_AMOUNT_INVALID") from None
        if not amount.is_finite() or amount <= 0:
            raise ValueError("X402_AMOUNT_INVALID")
        return value


def parse_request(data: dict) -> X402Request:
    """Validate ``data``; a bad URL or amount raises its closed :class:`Refusal`."""
    from pydantic import ValidationError

    try:
        return X402Request.model_validate(data)
    except ValidationError as exc:
        for error in exc.errors():
            message = str(error.get("msg", ""))
            for code in ("X402_URL_INVALID", "X402_AMOUNT_INVALID"):
                if code in message:
                    raise Refusal(code) from None
        raise Refusal("X402_REQUEST_INVALID") from None
