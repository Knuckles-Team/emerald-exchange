"""Each XRPL class reaches the core namespace and the manifest digest matches."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest
from scion_sdk.testing.ontology_rollup import (
    CORE_NAMESPACE,
    orphan_classes,
    parse_triples,
)

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-XRPL-R013")

ONTOLOGY = Path(__file__).resolve().parents[1] / "emerald_exchange" / "ontology"
SUBCLASS = "http://www.w3.org/2000/01/rdf-schema#subClassOf"
CLASS = "http://www.w3.org/2002/07/owl#Class"
TYPE = "http://www.w3.org/1999/02/22-rdf-syntax-ns#type"


def test_xrpl_ontology_pack():
    path = ONTOLOGY / "xrpl.ttl"
    triples = parse_triples(path.read_text())
    classes = {s for s, p, o in triples if p == TYPE and o == CLASS}
    assert len(classes) >= 8 and not orphan_classes(path)
    supers = {
        c: {o for s, p, o in triples if s == c and p == SUBCLASS} for c in classes
    }
    assert all(any(o.startswith(CORE_NAMESPACE) for o in supers[c]) for c in classes)
    base = "https://knuckles-team.github.io/ontology/xrpl#"
    for name, core in {
        "XrplPayment": "Activity",
        "XrplEscrow": "Activity",
        "XrplOffer": "Activity",
        "XrplTransaction": "Activity",
        "Rlusd": "FinancialInstrument",
        "RiskConstraint": "RiskSnapshot",
        "AgentAttribution": "Agent",
    }.items():
        assert CORE_NAMESPACE + core in supers[base + name]
    assert "owl:imports" not in path.read_text()  # the pack does not import core

    manifest = json.loads((ONTOLOGY / "migrations" / "manifest.json").read_text())
    entry = next(m for m in manifest["migrations"] if m["file"] == "xrpl.ttl")
    assert entry["digest"] == "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()
