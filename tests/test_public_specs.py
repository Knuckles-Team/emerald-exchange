"""Check the public specification structure without a live service."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPECS = ROOT / "specs"
REQUIRED = {"spec.md", "plan.md", "test-spec.md", "tasks.md", "status.json"}
REGISTER = REQUIRED | {"requirements.md"}
DELIVERY = {
    "UNKNOWN",
    "SPECIFIED",
    "BUILDING",
    "BUILT",
    "LANDED",
    "VERIFIED",
    "CLOSED",
    "DEFERRED",
    "REJECTED",
}
ACCEPTANCE = {"NOT_AUDITED", "PENDING", "ACCEPTED", "FAILED"}
PRIVATE_REFERENCE = re.compile(
    r"plans/|gitlab|homelab|/home/|workspace/|\bEH-\d{1,3}\b|\bRF-\d{3}\b",
    re.IGNORECASE,
)


@pytest.fixture(scope="module", autouse=True)
def generated_status() -> None:
    """Write the generated ``specs/*/status.json`` the way the standard does.

    The documents are derived data (never committed), so the checks below read
    what ``pipelines-hook spec-status --write`` computes from the tree and its
    Git history.
    """
    command = (
        [shutil.which("pipelines-hook")]
        if shutil.which("pipelines-hook")
        else [
            shutil.which("uvx") or "uvx",
            "--python",
            "3.12",
            "--from",
            "git+https://github.com/Knuckles-Team/pipelines.git@main",
            "--with",
            "pyyaml>=6",
            "pipelines-hook",
        ]
    )
    done = subprocess.run(
        [*command, "spec-status", "--write", "--root", str(ROOT)],
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert done.returncode == 0, done.stdout[-500:] + done.stderr[-500:]


def test_public_spec_scaffold_and_status() -> None:
    assert (SPECS / "README.md").is_file()
    assert (ROOT / ".specify/memory/constitution.md").is_file()
    # Spec templates are vended by pipelines into .specify/templates/.
    assert any((ROOT / ".specify/templates").glob("*-template.md"))

    features = [path for path in SPECS.iterdir() if path.is_dir()]
    assert features
    owned_ids: set[str] = set()
    for feature in features:
        assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", feature.name), feature
        assert REGISTER <= {path.name for path in feature.iterdir()}, feature
        status = json.loads((feature / "status.json").read_text())
        assert status["schema_version"] in (1, 2), feature
        assert status["owner_repo"] == "emerald-exchange", feature
        assert status["spec_id"] not in owned_ids, feature
        owned_ids.add(status["spec_id"])
        entries = status["requirements"]
        assert status["requirement_ids"] == [entry["id"] for entry in entries], feature
        defined = (feature / "requirements.md").read_text()
        for entry in entries:
            assert entry["title"] and entry["delivery_state"] in DELIVERY, entry
            if status["schema_version"] == 1:
                assert isinstance(entry["evidence"], list), entry
            else:
                assert isinstance(entry["landed_in"], list), entry
                assert isinstance(entry["verified_by"], list), entry
            assert f"`{entry['id']}`" in defined, entry
        assert status["delivery_state"] in DELIVERY, feature
        if status["schema_version"] == 1:
            assert status["acceptance_state"] in ACCEPTANCE, feature
            assert isinstance(status["evidence"], list), feature
        assert status["spec_id"] in (feature / "spec.md").read_text(), feature


def test_public_specs_have_no_private_dependencies() -> None:
    for path in SPECS.rglob("*"):
        if path.is_file():
            assert not PRIVATE_REFERENCE.search(path.read_text()), path
