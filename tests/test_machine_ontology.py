"""The order, stage and halt machines are classes in the pack ontology (EMERALD-OPS-R028, R029, R030)."""

from __future__ import annotations

from pathlib import Path

import pyoxigraph as ox
import pytest

from emerald_exchange.order_machine import TERMINALS, OrderStatus
from emerald_exchange.risk_guards import HaltState, Stage

PACK = Path(__file__).resolve().parents[1] / "emerald_exchange/ontology/quant.ttl"
FIN = "https://knuckles-team.github.io/ontology/connector/emerald/finance#"
CORE = "https://knuckles-team.github.io/ontology/core#"
SUB = "http://www.w3.org/2000/01/rdf-schema#subClassOf"


def _store() -> ox.Store:
    store = ox.Store()
    store.load(path=str(PACK), format=ox.RdfFormat.TURTLE)
    return store


def _forms(parent: str) -> dict[str, bool]:
    """Stored form -> whether the class is terminal, for the subclasses of ``fin:<parent>``."""
    store = _store()
    rows = store.query(
        f"SELECT ?f ?t WHERE {{ ?c <{SUB}> <{FIN}{parent}> ; <{CORE}storedForm> ?f . "
        f"BIND(EXISTS {{ ?c <{SUB}> <{CORE}TerminalState> }} AS ?t) }}"
    )
    return {str(r["f"].value): str(r["t"].value) == "true" for r in rows}


@pytest.mark.spec("EMERALD-OPS-R028")
def test_the_order_lifecycle_class_has_one_subclass_per_state() -> None:
    assert _forms("OrderLifecycle") == {s.value: s in TERMINALS for s in OrderStatus}


@pytest.mark.spec("EMERALD-OPS-R029")
def test_the_execution_stage_class_has_one_subclass_per_stage() -> None:
    assert _forms("ExecutionStage") == {s.value: False for s in Stage}


@pytest.mark.spec("EMERALD-OPS-R030")
def test_the_trading_halt_class_has_one_subclass_per_state() -> None:
    assert _forms("TradingHaltState") == {s.value: False for s in HaltState}
