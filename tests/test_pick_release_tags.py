from __future__ import annotations

from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = REPO_ROOT / ".github/workflows/install-e2e.yml"


def test_release_workflow_triggers_for_iot_and_pi2_tags() -> None:
    workflow = WORKFLOW.read_text()
    assert "- 'iot-v*'" in workflow
    assert "- 'v[0-9]+.[0-9]+-pi2'" in workflow
    assert "- 'v[0-9]+.[0-9]+.[0-9]+-pi2'" in workflow
