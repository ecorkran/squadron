"""When a Claude agent starts through ``squadron-agent``."""

from __future__ import annotations

import json
import logging
from pathlib import Path

import pytest

from squadron.config.manager import set_config
from squadron.core.confined_agent import LAUNCHER_NAME
from squadron.core.models import AgentConfig
from squadron.providers.sdk import confinement
from squadron.providers.sdk.provider import ClaudeSDKProvider

_SANDBOX_ON = json.dumps({"sandbox": {"enabled": True}})
_SANDBOX_OFF = json.dumps({"sandbox": {"enabled": False}})


@pytest.fixture(autouse=True)
def supported(monkeypatch: pytest.MonkeyPatch, patch_config_paths: dict[str, Path]) -> None:
    monkeypatch.setattr(confinement, "unsupported_reason", lambda: None)
    monkeypatch.setattr(confinement, "find_claude", lambda: "/usr/bin/claude")
    monkeypatch.setattr(
        confinement, "MANAGED_SETTINGS", patch_config_paths["user"].parent / "managed.json"
    )
    confinement._warn_unconfined.cache_clear()  # pyright: ignore[reportPrivateUsage]


def _options(
    cwd: Path, sources: list[str] | None = None, claude_settings: str | None = None
) -> dict[str, str]:
    return confinement.confined_cli_options(
        cwd=str(cwd), setting_sources=sources, claude_settings=claude_settings
    )


def _write_settings(cwd: Path, text: str, name: str = "settings.json") -> None:
    (cwd / ".claude").mkdir(exist_ok=True)
    (cwd / ".claude" / name).write_text(text)


def test_an_agent_is_confined_by_default(tmp_path: Path) -> None:
    assert Path(_options(tmp_path)["cli_path"]).name == LAUNCHER_NAME


async def test_the_provider_starts_its_agents_confined(tmp_path: Path) -> None:
    config = AgentConfig(name="a", agent_type="sdk", provider="sdk", cwd=str(tmp_path))

    agent = await ClaudeSDKProvider().create_agent(config)

    cli_path = agent._options.cli_path  # pyright: ignore[reportPrivateUsage]
    assert cli_path is not None and Path(cli_path).name == LAUNCHER_NAME


def test_the_config_key_turns_it_off(tmp_path: Path) -> None:
    set_config(confinement.CONFINE_SIGNALS_KEY, "false")

    assert _options(tmp_path) == {}


def test_not_added_to_claude_codes_own_sandbox(tmp_path: Path) -> None:
    _write_settings(tmp_path, _SANDBOX_ON)

    assert _options(tmp_path) == {}
    assert _options(tmp_path, ["project"]) == {}
    assert _options(tmp_path, claude_settings=_SANDBOX_ON) == {}


def test_a_settings_file_the_agent_does_not_load_does_not_count(tmp_path: Path) -> None:
    _write_settings(tmp_path, _SANDBOX_ON)

    assert _options(tmp_path, [])


def test_the_strongest_settings_source_decides(tmp_path: Path) -> None:
    _write_settings(tmp_path, _SANDBOX_ON)
    _write_settings(tmp_path, _SANDBOX_OFF, "settings.local.json")

    assert _options(tmp_path)


@pytest.mark.parametrize("text", ["{not json", "[]", '{"sandbox": true}', "{}"])
def test_settings_that_say_nothing_about_a_sandbox(tmp_path: Path, text: str) -> None:
    _write_settings(tmp_path, text)

    assert _options(tmp_path)


def test_an_unsupported_machine_gets_one_warning(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    monkeypatch.setattr(confinement, "unsupported_reason", lambda: "no support on win32")

    with caplog.at_level(logging.WARNING):
        assert _options(tmp_path) == {}
        assert _options(tmp_path) == {}

    assert [record.message for record in caplog.records] == [
        "Claude agents can stop processes they did not start: no support on win32"
    ]


def test_an_administrators_settings_outrank_the_others(tmp_path: Path) -> None:
    confinement.MANAGED_SETTINGS.write_text(_SANDBOX_ON)
    assert _options(tmp_path, [], claude_settings=_SANDBOX_OFF) == {}

    confinement.MANAGED_SETTINGS.write_text(_SANDBOX_OFF)
    assert _options(tmp_path, claude_settings=_SANDBOX_ON)


def test_a_settings_file_with_a_byte_order_mark_counts(tmp_path: Path) -> None:
    _write_settings(tmp_path, "\ufeff" + _SANDBOX_ON)

    assert _options(tmp_path) == {}


@pytest.mark.parametrize(
    ("missing", "says"),
    [("_launcher", "reinstall squadron"), ("find_claude", "nor on PATH")],
)
def test_a_missing_part_leaves_the_search_to_the_sdk(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
    missing: str,
    says: str,
) -> None:
    monkeypatch.setattr(confinement, missing, lambda: None)

    assert _options(tmp_path) == {}
    assert says in caplog.text


def test_an_unsupported_platform_is_named_before_a_missing_launcher(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    monkeypatch.setattr(confinement, "unsupported_reason", lambda: "no support on win32")
    monkeypatch.setattr(confinement, "_launcher", lambda: None)

    assert _options(tmp_path) == {}
    assert "win32" in caplog.text and "reinstall" not in caplog.text
