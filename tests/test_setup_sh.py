"""Regression tests for setup.sh config generation (~/.aibrain-eu/config.json)."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

from aibrain_eu.config import AIBrainEuConfig

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_setup_sh_writes_json_config_read_by_aibrain_eu_config(tmp_path):
    """setup.sh must create ~/.aibrain-eu/config.json readable by AIBrainEuConfig."""
    repo_copy = tmp_path / "ai-brain-eu"
    (repo_copy / "aibrain_eu").mkdir(parents=True)
    shutil.copy2(REPO_ROOT / "setup.sh", repo_copy / "setup.sh")
    shutil.copy2(REPO_ROOT / "config.toml.template", repo_copy / "config.toml.template")
    shutil.copy2(REPO_ROOT / "aibrain_eu" / "config.py", repo_copy / "aibrain_eu" / "config.py")
    # Pre-create sibling directory so setup.sh does not attempt network git clone.
    (tmp_path / "drafting-agents-core").mkdir()

    fake_home = tmp_path / "home"
    fake_home.mkdir()
    env = os.environ.copy()
    env["HOME"] = str(fake_home)

    proc = subprocess.run(
        ["bash", str(repo_copy / "setup.sh")],
        cwd=str(repo_copy),
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )

    config_json = fake_home / ".aibrain-eu" / "config.json"
    assert config_json.is_file(), f"Missing {config_json}; stdout={proc.stdout!r}"
    assert not (fake_home / ".aibrain_eu" / "config.toml").exists()

    parsed = json.loads(config_json.read_text(encoding="utf-8"))
    assert parsed["collection_name"] == "aibrain_eu_drawers"
    assert parsed["palace_path"] == str(fake_home / ".aibrain-eu" / "palace")

    cfg = AIBrainEuConfig(config_dir=fake_home / ".aibrain-eu")
    assert cfg.collection_name == "aibrain_eu_drawers"
    assert cfg.palace_path == str(fake_home / ".aibrain-eu" / "palace")
