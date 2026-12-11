---
name: emerald-exchange-dca
skill_type: skill
description: >-
  Curated dollar-cost-averaging knowledge from designated public sources, with every
  mechanical trading rule mapped to a versioned EG StrategySpec or marked UNMAPPED.
  Use for informational DCA questions and source provenance. Do NOT use to place,
  authorize or schedule an order; no media-derived content invokes the order tools.
license: MIT
tags: [emerald-exchange, dca, strategy-links, media-intake]
metadata:
  author: Knuckles-Team
  version: '0.1.0'
---
# Emerald Exchange - Dollar-Cost Averaging

Scope: the curated DCA skill of the finance media intake (EMERALD-MEDIA-R001). It
separates what a designated source demonstrates from what it asserts, and maps every
mechanical trading rule to an EG `StrategySpec` stable ID and version, or marks it
`UNMAPPED`. An UNMAPPED rule can never drive a recommendation, and a rule is only
promoted on a sealed `BacktestRun`.

## Designated sources

| Source | Topic | Intake method |
|---|---|---|
| https://www.investopedia.com/terms/d/dollarcostaveraging.asp | Dollar-cost averaging | Read article directly with URL and capture time |
| https://youtube.com/shorts/aa4j13o1gWk | DCA | `media-watch`, English captions (`en`) |
| https://youtube.com/watch?v=wENEfGzuRVA | DCA | `media-watch`, English captions (`en`) |
| https://youtube.com/watch?v=mQS1tCQUiAM | DCA | `media-watch`, English captions (`en`) |
| https://www.youtube.com/watch?v=W15yaLU--KA | Gold and leverage | `media-watch`, English captions (`en`) |

Captions are requested as `en` explicitly, never as a wildcard. Each capture records
the URL, the capture time, the caption language and the media, caption and frame
state in `capture_log.json` beside this file; media-downloader's `media-watch` owns
the capture. Missing captions or frames stay visible; nothing fills the gap.

## Procedure

1. When a question names a specific asset, read its current quote
   (`emerald_exchange_get_quote`) for context; the skill's rules interpret the
   schedule, never the price.
2. Run `media-watch` for each designated video and record the capture in
   `capture_log.json` (URL, capture time, `en` captions, media/caption/frame state).
3. Label every statement in this skill `source_demonstrated`, `source_claim`,
   `editor_inference` or `verified`; a capture log entry never merges the two.
4. Map each mechanical trading rule in `rule_links.json` to its `StrategySpec`
   stable ID and version, or mark it `UNMAPPED`.
5. Promote a rule only through `emerald_strategy` action `promote`, which refuses an
   UNMAPPED rule with `STRATEGY_UNMAPPED` and a rule without a sealed `BacktestRun`
   with `STRATEGY_UNVALIDATED`.

## Statements

| Statement | Label | Basis |
|---|---|---|
| Dollar-cost averaging invests a fixed amount at each scheduled contribution date instead of timing the market. | `source_claim` | The designated article asserts it; not yet captured and demonstrated here. |
| A fixed-amount DCA rule evaluates into a proposed buy of the configured amount on each contribution date. | `verified` | The engine's versioned `StrategySpec` evaluator decides this deterministically (MEDULLA-FINANCE-PRIMITIVES-R007.1). |
| Splitting one contribution across several assets reduces single-asset timing risk. | `editor_inference` | An inference from the mechanics, asserted by no designated source. |
| A video narrator's claimed return figures are illustrative, not evidence. | `source_claim` | Narrator confidence and popularity are never an evidence substitute. |

## Rule mappings

| Rule | Mapping |
|---|---|
| `dca-fixed-amount` — invest a fixed cash amount on each scheduled contribution date. | `StrategySpec` `DollarCostAverageFixedAmount` version 1. |
| `dca-by-shares` — buy a fixed number of shares on each scheduled date. | `UNMAPPED`; the engine contract does not evaluate it. |
| `value-averaging` — target a portfolio value and contribute the difference. | `UNMAPPED`; the engine contract does not evaluate it. |

The DCA skill references schedule, amount policy and value-averaging variants only
where the tested strategy contract supports them; the unsupported variants stay
`UNMAPPED` until the engine evaluates them.

## Warnings

- No media-derived content invokes `mcp_orders` or authorizes a live trade.
- Every recommendation this skill can inform is informational and can abstain.
- A claim affects a recommendation only after a sealed `BacktestRun` with purged
  out-of-sample validation, deflated Sharpe, probability of backtest overfitting,
  costs and versioned evidence exists (MEDULLA-FINANCE-PRIMITIVES-R008).

## What would change this skill

- A capture log demonstrating a step or a contradiction on screen supersedes the
  matching `source_claim` with a time-coded `source_demonstrated` statement.
- The engine evaluating `dca-by-shares` or `value-averaging` maps those rules and
  removes them from `UNMAPPED`.
- A sealed `BacktestRun` for `dca-fixed-amount` lets the rule pass the promotion
  gate; until then promotion refuses `STRATEGY_UNVALIDATED`.
