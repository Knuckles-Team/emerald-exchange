"""The x402 request model and the SDK types it reuses."""

from __future__ import annotations

import pytest
import scion_sdk.payments as sdk

from emerald_exchange._cfg import Refusal
from emerald_exchange.x402 import models
from emerald_exchange.x402.models import X402Request, parse_request

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-X402-R001")


def test_intent_resource_pricing_models():
    request = parse_request(
        {"resource": "https://api.example/data", "max_amount": "2.5"}
    )
    assert (
        request.method == "GET"
        and request.currency == "RLUSD"
        and request.chain == "xrpl"
    )
    assert X402Request.model_validate(request.model_dump()) == request
    assert models.PaymentChallenge is sdk.PaymentChallenge  # no second copy
    assert models.PaymentProof is sdk.PaymentProof

    for bad in ("http://api.example/data", "ftp://x/y", "not a url"):
        with pytest.raises(Refusal) as url:
            parse_request({"resource": bad, "max_amount": "1"})
        assert url.value.code == "X402_URL_INVALID"
    for bad in ("0", "-1", "abc", "NaN"):
        with pytest.raises(Refusal) as amount:
            parse_request({"resource": "https://a.example/x", "max_amount": bad})
        assert amount.value.code == "X402_AMOUNT_INVALID"
    with pytest.raises(Refusal) as extra:
        parse_request(
            {"resource": "https://a.example/x", "max_amount": "1", "surprise": 1}
        )
    assert extra.value.code == "X402_REQUEST_INVALID"
