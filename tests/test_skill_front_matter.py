"""Every packaged skill has a front matter the knowledge engine accepts."""

from pathlib import Path

import pytest

import emerald_exchange

SKILLS = sorted((Path(emerald_exchange.__file__).parent / "skills").glob("*/SKILL.md"))


@pytest.mark.spec("CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R007")
def test_the_front_matter_of_every_skill_is_plain_text() -> None:
    fronts = {
        path.parent.name: path.read_text(encoding="utf-8")
        .removeprefix("---\n")
        .partition("\n---\n")[0]
        for path in SKILLS
    }
    assert len(fronts) > 10
    assert {
        name: front for name, front in fronts.items() if set(front) & set("&*!{}")
    } == {}
