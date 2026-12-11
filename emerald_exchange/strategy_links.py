"""Strategy rule links — EMERALD-MEDIA-R001.

Every mechanical trading rule of a curated Emerald skill carries an EG
``StrategySpec`` stable ID and version, or the value ``UNMAPPED``. An
UNMAPPED rule can never drive a recommendation, and a rule is promoted
only on evidence that is a sealed ``BacktestRun``
(MEDULLA-FINANCE-PRIMITIVES-R008). The links live in each packaged
skill's ``rule_links.json``; media captures live beside them as
``capture_log.json``, written by media-downloader's ``media-watch``.

The guard here refuses; it never fills a gap: a rule without a mapping
is refused ``STRATEGY_UNMAPPED``, and a rule whose evidence is not a
sealed ``BacktestRun`` is refused ``STRATEGY_UNVALIDATED``.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from emerald_exchange._cfg import Refusal

#: The value a mechanical trading rule carries when no StrategySpec maps it.
UNMAPPED = "UNMAPPED"

#: Refusal codes of :func:`require_mapped_strategy`.
STRATEGY_UNMAPPED = "STRATEGY_UNMAPPED"
STRATEGY_UNVALIDATED = "STRATEGY_UNVALIDATED"

#: The packaged skills directory the rule links are loaded from by default.
SKILLS_ROOT = Path(__file__).parent / "skills"

#: The per-skill file that carries one skill's mechanical rule mappings.
RULE_LINKS_FILE = "rule_links.json"


class StrategyLinkRefusal(Refusal):
    """A closed refusal of :func:`require_mapped_strategy`."""


def load_rule_links(skills_root: Path | None = None) -> dict[str, dict[str, Any]]:
    """The catalog of mechanical rules mapped by the packaged skills.

    Each ``<skill>/rule_links.json`` maps a rule id to its mapping: the
    ``StrategySpec`` stable ID and version, or ``UNMAPPED``, plus the
    sealed ``BacktestRun`` evidence when one exists. Rule ids are unique
    across the catalog.
    """
    root = SKILLS_ROOT if skills_root is None else skills_root
    links: dict[str, dict[str, Any]] = {}
    for path in sorted(root.glob("*/" + RULE_LINKS_FILE)):
        try:
            table = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(table, Mapping):
            for rule_id, rule in table.items():
                if isinstance(rule, Mapping):
                    links[str(rule_id)] = dict(rule)
    return links


def resolve_rule(
    links: Mapping[str, Mapping[str, Any]], rule_id: str
) -> Mapping[str, Any] | None:
    """The mapping of ``rule_id``, or ``None`` when no rule carries it."""
    rule = links.get(rule_id)
    return rule if isinstance(rule, Mapping) else None


def require_mapped_strategy(
    rule: Mapping[str, Any], *, require_sealed_run: bool
) -> None:
    """Refuse a rule that must not drive a recommendation.

    An UNMAPPED rule — one without a ``StrategySpec`` stable ID and
    version — raises :class:`StrategyLinkRefusal` with
    ``STRATEGY_UNMAPPED``. When ``require_sealed_run`` is set, a rule
    whose evidence is not a sealed ``BacktestRun`` raises with
    ``STRATEGY_UNVALIDATED``. A mapped rule with sealed evidence passes.
    """
    spec_id = str(rule.get("strategy_spec_id") or "").strip()
    if not spec_id or spec_id == UNMAPPED:
        raise StrategyLinkRefusal(
            STRATEGY_UNMAPPED, "the rule carries no StrategySpec mapping"
        )
    version = rule.get("strategy_spec_version")
    if not isinstance(version, int) or isinstance(version, bool) or version < 1:
        raise StrategyLinkRefusal(
            STRATEGY_UNMAPPED, "the StrategySpec mapping carries no version"
        )
    if require_sealed_run and not _is_sealed_backtest(rule.get("backtest_run")):
        raise StrategyLinkRefusal(
            STRATEGY_UNVALIDATED, "the rule carries no sealed BacktestRun"
        )


def _is_sealed_backtest(run: Any) -> bool:
    """Whether ``run`` is a sealed BacktestRun with the mandated evidence.

    MEDULLA-FINANCE-PRIMITIVES-R008 seals a run with purged
    combinatorial cross-validation, deflated Sharpe, probability of
    backtest overfitting, transaction costs and versioned data
    revisions. The check is structural: the engine seals, this only
    refuses what is not sealed.
    """
    if not isinstance(run, Mapping):
        return False
    digest = run.get("digest")
    if not isinstance(digest, str) or not digest:
        return False
    validation = run.get("validation")
    if not isinstance(validation, Mapping):
        return False
    for key in ("cpcv_min_train", "cpcv_splits"):
        value = validation.get(key)
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            return False
    for key in ("deflated_sharpe", "observed_sharpe", "probability_backtest_overfit"):
        value = validation.get(key)
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            return False
    draft = run.get("draft")
    if not isinstance(draft, Mapping):
        return False
    if not isinstance(draft.get("costs"), Mapping) or not draft["costs"]:
        return False
    revisions = draft.get("data_revisions")
    if not isinstance(revisions, list) or not revisions:
        return False
    return True
