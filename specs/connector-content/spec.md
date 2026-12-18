# CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT — The connector serves its packaged content

Part: conn.finance.emerald-exchange — emerald-exchange

Owner: emerald-exchange. Cross-repo IDs: `SDK-CONNECTOR-CONTROL-R071`, `SDK-CONNECTOR-CONTROL-R073`.

## Purpose and user stories

The `emerald-exchange-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

## Why a new spec

The specs of this repository were read; none owns this capability. This spec states it for this connector only.

## Scope and interfaces

In scope: the rows of [requirements.md](requirements.md). Out of scope: the SDK modules and the engine, which own the shared capabilities.

## User Scenarios & Testing

### User Story 1 - The connector serves its packaged content (Priority: P1)

The `emerald-exchange-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

**Acceptance Scenarios**:

1. **Given** the connector is configured, **When** the behaviour of row `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R001` (default content) is exercised, **Then** `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Test: `tests/test_default_content_surfaces.py::test_default_content_surfaces`.
2. **Given** the connector is configured, **When** the behaviour of row `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R002` (serve the chain trade log tool) is exercised, **Then** serve the chain trade log tool.
3. **Given** the connector is configured, **When** the behaviour of row `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R003` (pack extends only the core ontology) is exercised, **Then** no core class or property is redeclared and no retired IRI base remains. Test: `tests/test_pack_extends_core.py::test_pack_declares_no_core_term`.
4. **Given** the connector is configured, **When** the behaviour of row `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R004` (surface completeness) is exercised, **Then** the SDK surface check reports no gap and the roll-up check reports no orphan class. Test: `tests/test_surface_contracts.py`.

### Edge Cases

- If `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R001` is not met, its proving test fails: default content.
- If `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R002` is not met, its proving test fails: serve the chain trade log tool.
- If `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R003` is not met, its proving test fails: pack extends only the core ontology.
- If `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R004` is not met, its proving test fails: surface completeness.

## Requirements

- **FR-001**: Default content. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R001`.
- **FR-002**: Serve the chain trade log tool. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R002`.
- **FR-003**: Pack extends only the core ontology. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R003`.
- **FR-004**: Surface completeness. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R004`.
- **FR-005**: Market data analyst agent. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R007`.
- **FR-006**: Emerald Exchange operator agent. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R008`.
- **FR-007**: Portfolio accountant agent: keep a faithful record of balances, positions and account activity. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R009`.
- **FR-008**: Trading desk agent. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R010`.
- **FR-009**: x402 purchasing operator agent. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R011`.
- **FR-010**: x402 spend-limit checker agent: report whether an x402 price fits the operator limits and halt state. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R012`.
- **FR-011**: XRPL escrow operator agent: pay for a work order through an escrow that releases on acceptance. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R013`.
- **FR-012**: XRPL payments operator agent: send one XRP or RLUSD payment only after the owner confirms its exact plan. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R014`.
- **FR-013**: XRPL spend-limit checker agent. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R015`.
- **FR-014**: Every prompt states what it changes and waits for approval on each destructive tool it names. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R016`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R001`.
- **SC-002**: Serve the chain trade log tool. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R002`.
- **SC-003**: No pack term redeclares a core term and no retired IRI base remains. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R003`.
- **SC-004**: The SDK surface and roll-up checks report no gap. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R004`.
- **SC-005**: The prompt `emerald-exchange-market-data-analyst` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R007`.
- **SC-006**: The prompt `emerald-exchange-operator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R008`.
- **SC-007**: The prompt `emerald-exchange-portfolio-accountant` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R009`.
- **SC-008**: The prompt `emerald-exchange-trading-desk` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R010`.
- **SC-009**: The prompt `x402_purchase` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R011`.
- **SC-010**: The prompt `x402_spending_limit_check` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R012`.
- **SC-011**: The prompt `xrpl_escrow_work` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R013`.
- **SC-012**: The prompt `xrpl_payment` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R014`.
- **SC-013**: The prompt `xrpl_spending_limit_check` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R015`.
- **SC-014**: Every prompt states what it changes and waits for approval on each destructive tool it names. Rows: `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R016`.

## Assumptions

- The external system is reachable with operator-supplied credentials.
- The SDK and engine contracts the rows cite are at the floors declared in `pyproject.toml`.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R001` | [plan.md](plan.md) | T-001 | [test-spec.md](test-spec.md) |
| FR-002 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R002` | [plan.md](plan.md) | T-002 | [test-spec.md](test-spec.md) |
| FR-003 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R003` | [plan.md](plan.md) | T-002 | [test-spec.md](test-spec.md) |
| FR-004 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R004` | [plan.md](plan.md) | T-004 | [test-spec.md](test-spec.md) |
| FR-005 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R007` | [plan.md](plan.md) | T-005 | [test-spec.md](test-spec.md) |
| FR-006 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R008` | [plan.md](plan.md) | T-006 | [test-spec.md](test-spec.md) |
| FR-007 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R009` | [plan.md](plan.md) | T-007 | [test-spec.md](test-spec.md) |
| FR-008 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R010` | [plan.md](plan.md) | T-008 | [test-spec.md](test-spec.md) |
| FR-009 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R011` | [plan.md](plan.md) | T-009 | [test-spec.md](test-spec.md) |
| FR-010 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R012` | [plan.md](plan.md) | T-010 | [test-spec.md](test-spec.md) |
| FR-011 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R013` | [plan.md](plan.md) | T-011 | [test-spec.md](test-spec.md) |
| FR-012 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R014` | [plan.md](plan.md) | T-012 | [test-spec.md](test-spec.md) |
| FR-013 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R015` | [plan.md](plan.md) | T-013 | [test-spec.md](test-spec.md) |
| FR-014 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R016` | plan.md Production caller chain | T-014 | tests/test_prompt_approval.py::test_every_prompt_waits_for_approval_on_the_destructive_tools_it_names |

## Cross-connector use cases

### CQ-1 Which holdings and their company records agree on one instrument?

Joins Position and CompanyRecord from emerald-exchange with Instrument from bellwether-mcp and Account from salesforce-agent.

- Join keys: the instrument symbol shared by the position, the company record and the listing.
- OWL: `core:Instrument` is the shared range of the symbol links; each record class is a `core:Artifact` subclass.
- SHACL: a symbol is a non-empty string of at most 16 characters; a quantity is a non-negative decimal.
- UQL: match (p:Position)-[:symbol]->(s), (c:CompanyRecord {symbol: s}), (i:Instrument {symbol: s}) return s, p.quantity, c.company_name, i.cmc_rank

### CQ-2 Which FX and commodity records price the instruments an account holds?

Joins MultiAssetRecord from emerald-exchange with Position from emerald-exchange, EconomicIndicator from bellwether-mcp and Instrument from bellwether-mcp.

- Join keys: the currency code and the instrument identifier of the record.
- OWL: `core:Artifact` is the parent of each record class; the currency is a literal code.
- SHACL: a rate and a price are positive decimals; an instrument identifier is a non-empty string.
- UQL: match (m:MultiAssetRecord), (p:Position) where m.currency = p.currency return m.instrument_id, m.price, p.symbol

### CQ-3 Which account valuations sit beside the benchmark levels they are measured against?

Joins Activity valuation and benchmark records from emerald-exchange with EconomicIndicator from bellwether-mcp and MacroEvent from bellwether-mcp.

- Join keys: the observation instant of the valuation and of the benchmark level.
- OWL: `core:Artifact` is the parent of Activity; the trade date is the shared time property.
- SHACL: a market value and a benchmark level are positive decimals; a trade date is an instant.
- UQL: match (v:Activity {activityKind: 'valuation'}), (b:Activity {activityKind: 'benchmark_level'}) where v.activityTradeDate = b.activityTradeDate return v.activityMarketValue, b.activityPrice
