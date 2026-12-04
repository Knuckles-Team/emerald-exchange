"""One XRPL session: the node connection, seed store, governor and kill switch."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from emerald_exchange.payments.governor import PaymentGovernor
from emerald_exchange.xrpl.client import XrplClient, connect
from emerald_exchange.xrpl.risk import xrpl_governor
from emerald_exchange.xrpl.wallet import SdkSeedStore, SeedStore


@dataclass
class XrplSession:
    risk_guard: Any
    governor: PaymentGovernor
    store: SeedStore
    connector: Callable[[], XrplClient]

    def client(self) -> XrplClient:
        return self.connector()


def default_session(risk_guard: Any) -> XrplSession:
    """The session the served tools use: testnet unless opted in, SDK seed store."""
    return XrplSession(risk_guard, xrpl_governor(risk_guard), SdkSeedStore(), connect)
