from __future__ import annotations

from pathlib import Path

from ruamel.yaml import YAML


REPO_ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = REPO_ROOT / ".github/workflows/install-e2e.yml"


def test_install_e2e_has_no_automatic_schedule_or_tag_push_triggers() -> None:
    workflow = YAML(typ="base").load(WORKFLOW.read_text(encoding="utf-8"))
    triggers = workflow["on"]
    assert "workflow_dispatch" in triggers
    assert "workflow_call" in triggers
    assert "schedule" not in triggers
    assert "push" not in triggers
