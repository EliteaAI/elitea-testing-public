"""config.Settings source order: .env.test wins locally, the process env wins in a factory session.

A factory session (FACTORY_TARGET_ENV set by factory/target.sh) must run against the
env the loop exported, even if a stale automation/.env.test names another env.
"""

from __future__ import annotations

import config
import pytest


@pytest.fixture
def env_file(tmp_path, monkeypatch):
    f = tmp_path / ".env.test"
    f.write_text("ELITEA_URL=https://dev.elitea.ai\nELITEA_PROJECT_ID=575\n", encoding="utf-8")
    monkeypatch.setenv("ELITEA_URL", "https://stage2.elitea.ai")
    monkeypatch.setenv("ELITEA_PROJECT_ID", "100")
    return f


def _load(env_file):
    return config.Settings(_env_file=str(env_file))


def test_env_file_wins_without_factory_target(env_file, monkeypatch):
    monkeypatch.delenv("FACTORY_TARGET_ENV", raising=False)
    s = _load(env_file)
    assert s.elitea_url == "https://dev.elitea.ai"
    assert s.elitea_project_id == 575


def test_process_env_wins_in_factory_session(env_file, monkeypatch):
    monkeypatch.setenv("FACTORY_TARGET_ENV", "STAGE2")
    s = _load(env_file)
    assert s.elitea_url == "https://stage2.elitea.ai"
    assert s.elitea_project_id == 100
