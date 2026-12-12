# Seam: engine kernel bindings for the served analysis tools

Provider: medulla MEDULLA-FINANCE-PRIMITIVES-R009.2
Provider: medulla MEDULLA-FINANCE-PRIMITIVES-R002.1.17
Provider: medulla MEDULLA-FINANCE-PRIMITIVES-R002.1.22
Consumer: emerald-exchange EMERALD-OPS-R021
Consumer: emerald-exchange EMERALD-OPS-R022
Consumer: emerald-exchange EMERALD-OPS-R023

## Wire shape

The consumer tools are thin MCP bindings: each action forwards its parameters to the engine
unchanged and returns the engine result verbatim. The cointegration and parametric-risk
actions ride `NumericEvaluate` (`Method::NumericEvaluate { op }`,
`crates/medulla-numeric/src/evaluation/registry.rs:151`) through the quant.ttl analysis
bindings and `emerald_exchange/_engine.py::run_analysis` (:78); the verdict action is a
FinanceMarket track-record verdict operation and rides the typed compute facade of scion-sdk
instead. The engine is the only calculator: no formula, threshold or default verdict lives in
the connector.

## Refusal codes

The engine refusal codes pass through as the stable wire code from
`emerald_exchange/_engine.py::engine_error` (:144). The cointegration operation refuses
`KERNEL_INPUT_SHORT`, `KERNEL_INPUT_NONFINITE`, `KERNEL_LENGTH_MISMATCH`,
`KERNEL_PARAM_INVALID` and `KERNEL_SINGULAR`; the parametric-risk operation refuses
`KERNEL_INPUT_NONFINITE` and `KERNEL_PARAM_INVALID`; the verdict operation refuses
`INVALID_ARGUMENT`. An unreachable engine returns the unavailable-engine payload and an
unserved binding returns the `not_served` payload with its handoff owner.

## Authoritative types

The medulla wire types own the shapes: `NumericEvaluateOp` in
`crates/medulla-types/src/numeric_kernel.rs:36` for the `cointegration` and `parametric_risk`
operations, the FinanceMarket verdict operation of
`MEDULLA-FINANCE-PRIMITIVES-R009.2` for the verdict, and the refusal mapping at
`crates/medulla-h-compute/src/numeric.rs:86`. The connector holds no mirror of any of them.

## Test vectors

The recorded engine replies of `tests/test_strategy_verdict_served.py`,
`tests/test_cointegration_action_served.py` and `tests/test_parametric_risk_served.py`
(planned) replay the vectors of the owning medulla rows, and each tool test asserts verbatim
passthrough plus one engine-refusal passthrough.
