"""Lazy medulla engine client — CONCEPT:EX-AHE.harness.ee-20.

The heavy quant math (market-making quotes, VPIN, Bayesian Kelly, backtest
validation, forensic accounting) lives in the Rust ``medulla`` engine and
is reached over its MessagePack/UDS client (``medulla.client``,
``client.finance.*``). This module is the single, lazy integration point for
emerald-exchange so that *importing* any controller/utility never requires a
running engine.

The client is probed once and cached. A failed probe is cached too (distinct from
"unprobed" via a sentinel), so a dead endpoint is never re-probed per call.
Callers must treat ``None`` as "engine unreachable" and degrade gracefully.
"""

from __future__ import annotations

import logging
import re
from typing import Any, NoReturn

logger = logging.getLogger(__name__)

ENGINE_REQUIRED_ERR = (
    "medulla engine unavailable. Set MEDULLA_ENDPOINT, "
    "MEDULLA_AUTH_SECRET_REF, MEDULLA_TENANT and "
    "MEDULLA_GRAPH and ensure the engine is running."
)

#: Namespace of the analysis -> algorithm -> served-method bindings in
#: ``ontology/quant.ttl``; medulla selects algorithms from it by SPARQL.
QUANT_VOCABULARY = "https://knuckles-team.github.io/ontology/connector/emerald/finance#"

#: The scope the engine requires for the served numeric kernels.
NUMERIC_SCOPE = "compute:numeric"

# Sentinel so a cached None ("engine not reachable") is distinct from "unprobed".
_UNPROBED = object()
_COMPUTE_CACHE: Any = _UNPROBED


def finance_compute() -> Any:
    """Return the cached SDK compute adapter, or ``None`` if unreachable.

    Connects through :func:`scion_sdk.compute.connect_compute`
    (``MEDULLA_*`` settings, compute and numeric scopes only). A failed probe is
    cached so a dead endpoint is never re-probed per call.
    """
    global _COMPUTE_CACHE
    if _COMPUTE_CACHE is not _UNPROBED:
        return _COMPUTE_CACHE
    from scion_sdk.compute import ComputeUnavailableError, connect_compute
    from scion_sdk.compute.engine import COMPUTE_SCOPES

    try:
        _COMPUTE_CACHE = connect_compute(scopes=(*COMPUTE_SCOPES, NUMERIC_SCOPE))
        logger.info("medulla engine connected; Rust quant compute enabled")
    except ComputeUnavailableError as exc:
        logger.warning("Operation failed: error_type=%s", type(exc).__name__)
        _COMPUTE_CACHE = None
    return _COMPUTE_CACHE


def finance_engine() -> Any:
    """Return the connected medulla client, or ``None`` if unreachable."""
    compute = finance_compute()
    return None if compute is None else compute.client


def analysis_iri(name: str) -> str:
    """The IRI of one analysis declared in ``ontology/quant.ttl``."""
    return f"{QUANT_VOCABULARY}{name}"


#: Owner the missing served methods are handed off to.
HANDOFF_OWNER = "medulla EG-FINANCE"


def run_analysis(name: str, /, **params: Any) -> Any:
    """Run one ``quant.ttl`` analysis in medulla.

    The graph selects the algorithm by SPARQL over the analysis bindings and
    runs its served method through :mod:`scion_sdk.compute`.

    Raises:
        ComputeUnavailableError: the engine is not configured or unreachable.
        MethodNotServedError: no served algorithm is bound to the analysis.
    """
    from scion_sdk.compute import ComputeUnavailableError

    compute = finance_compute()
    if compute is None:
        raise ComputeUnavailableError(ENGINE_REQUIRED_ERR)
    binding = compute.select_algorithms(
        analysis_iri(name), vocabulary=QUANT_VOCABULARY
    )[0]
    if (
        binding.method == "numeric.evaluate"
        and binding.op
        and not callable(
            getattr(getattr(compute.client, "numeric", None), "evaluate", None)
        )
    ):
        # Temporary bridge, removed when medulla publishes numeric.evaluate;
        # see specs/x402/research.md, "Temporary bridge: per-op numeric calls".
        # The connected client serves each numeric op as its own method.
        return compute.call(f"numeric.{binding.op}", **params)
    return compute.run(binding, **params)


def refuse(name: str) -> NoReturn:
    """Refuse an analysis medulla does not serve yet."""
    from scion_sdk.compute import MethodNotServedError

    raise MethodNotServedError(analysis_iri(name), handoff=HANDOFF_OWNER)


_CODE = re.compile(r"(?:^|: |, |\n)([A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+)(?::|\b)")


def refusal_code(exc: BaseException) -> str | None:
    """The stable code an engine or SDK refusal carries, or ``None``."""
    code = getattr(exc, "code", None)
    if isinstance(code, str) and _CODE.fullmatch(f"{code}:"):
        return code
    detail = getattr(exc, "detail", None)
    match = _CODE.search(detail if isinstance(detail, str) else str(exc))
    return match.group(1) if match else None


def require_compute() -> Any:
    """The connected compute adapter.

    Raises:
        ComputeUnavailableError: the engine is not configured or unreachable.
    """
    from scion_sdk.compute import ComputeUnavailableError

    compute = finance_compute()
    if compute is None:
        raise ComputeUnavailableError(ENGINE_REQUIRED_ERR)
    return compute


def engine_error(exc: BaseException) -> dict[str, Any]:
    """The tool payload for an unavailable engine, an unserved analysis or a
    refusal that carries a stable engine code."""
    from scion_sdk.compute import ComputeRefusal, MethodNotServedError

    if isinstance(exc, MethodNotServedError):
        return {
            "error": "not_served",
            "method": exc.method,
            "handoff": exc.handoff or HANDOFF_OWNER,
        }
    if isinstance(exc, ComputeRefusal | ValueError):
        code = refusal_code(exc)
        if code is not None:
            return {"error": code}
    return {"error": ENGINE_REQUIRED_ERR}


def reset_engine_cache() -> None:
    """Drop the cached client probe (primarily for tests)."""
    global _COMPUTE_CACHE
    _COMPUTE_CACHE = _UNPROBED
