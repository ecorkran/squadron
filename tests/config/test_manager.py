"""Tests for config manager — load, merge, persist."""

from __future__ import annotations

from pathlib import Path

import pytest
import tomli_w
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.config.keys import CHECKS_COMMANDS_KEY
from squadron.config.manager import (
    get_config,
    load_config,
    read_check_commands,
    resolve_config_source,
    set_config,
    unset_config,
)
from tests.conftest import run_test_git


class TestLoadConfig:
    """Test config loading and precedence merging."""

    def test_defaults_when_no_files(self, patch_config_paths: dict[str, Path]) -> None:
        config = load_config()
        assert config["cwd"] == "."
        assert config["verbosity"] == 0
        assert config["default_rules"] is None
        assert config["default_model"] is None

    def test_user_config_overrides_defaults(self, patch_config_paths: dict[str, Path]) -> None:
        user_file = patch_config_paths["user"]
        with open(user_file, "wb") as f:
            tomli_w.dump({"verbosity": 1, "cwd": "/home/user/project"}, f)

        config = load_config()
        assert config["verbosity"] == 1
        assert config["cwd"] == "/home/user/project"
        assert config["default_rules"] is None  # still default

    def test_project_config_overrides_user(self, patch_config_paths: dict[str, Path]) -> None:
        user_file = patch_config_paths["user"]
        project_file = patch_config_paths["project"]

        with open(user_file, "wb") as f:
            tomli_w.dump({"verbosity": 1, "cwd": "/user/path"}, f)
        with open(project_file, "wb") as f:
            tomli_w.dump({"cwd": "./project/path"}, f)

        config = load_config()
        assert config["cwd"] == "./project/path"  # project wins
        assert config["verbosity"] == 1  # user value (no project override)

    def test_precedence_chain(self, patch_config_paths: dict[str, Path]) -> None:
        user_file = patch_config_paths["user"]
        project_file = patch_config_paths["project"]

        with open(user_file, "wb") as f:
            tomli_w.dump(
                {"cwd": "/user", "verbosity": 1, "default_rules": "user.md"},
                f,
            )
        with open(project_file, "wb") as f:
            tomli_w.dump({"cwd": "/project", "default_rules": "project.md"}, f)

        config = load_config()
        assert config["cwd"] == "/project"
        assert config["verbosity"] == 1
        assert config["default_rules"] == "project.md"

    def test_unknown_keys_in_files_ignored(self, patch_config_paths: dict[str, Path]) -> None:
        user_file = patch_config_paths["user"]
        with open(user_file, "wb") as f:
            tomli_w.dump({"unknown_key": "value", "verbosity": 2}, f)

        config = load_config()
        assert "unknown_key" not in config
        assert config["verbosity"] == 2


class TestGetConfig:
    """Test single-key access."""

    def test_returns_single_value(self, patch_config_paths: dict[str, Path]) -> None:
        assert get_config("cwd") == "."

    def test_unknown_key_raises(self, patch_config_paths: dict[str, Path]) -> None:
        with pytest.raises(KeyError, match="Unknown config key"):
            get_config("nonexistent")


class TestSetConfig:
    """Test config persistence."""

    def test_creates_user_config(self, patch_config_paths: dict[str, Path]) -> None:
        set_config("cwd", "/new/path")
        assert get_config("cwd") == "/new/path"
        assert patch_config_paths["user"].exists()

    def test_creates_directories(self, tmp_path: Path) -> None:
        from unittest.mock import patch as mock_patch

        deep_path = tmp_path / "a" / "b" / "c" / "config.toml"
        with (
            mock_patch(
                "squadron.config.manager.user_config_path",
                return_value=deep_path,
            ),
            mock_patch(
                "squadron.config.manager.project_config_path",
                return_value=tmp_path / "proj" / ".squadron.toml",
            ),
        ):
            set_config("cwd", "/test")
            assert deep_path.exists()

    def test_project_flag_writes_project_config(self, patch_config_paths: dict[str, Path]) -> None:
        set_config("cwd", "/project/dir", project=True)
        assert patch_config_paths["project"].exists()
        assert get_config("cwd") == "/project/dir"

    def test_coerces_int_value(self, patch_config_paths: dict[str, Path]) -> None:
        set_config("verbosity", "2")
        assert get_config("verbosity") == 2

    def test_unknown_key_raises(self, patch_config_paths: dict[str, Path]) -> None:
        with pytest.raises(KeyError, match="Unknown config key"):
            set_config("bogus", "value")

    def test_preserves_existing_keys(self, patch_config_paths: dict[str, Path]) -> None:
        set_config("cwd", "/first")
        set_config("verbosity", "1")
        assert get_config("cwd") == "/first"
        assert get_config("verbosity") == 1

    def test_default_model_round_trip(self, patch_config_paths: dict[str, Path]) -> None:
        set_config("default_model", "opus")
        assert get_config("default_model") == "opus"


class TestUnsetConfig:
    """Any key in the chosen file can be removed, known or not (390 D3)."""

    @pytest.mark.parametrize("project", [True, False], ids=["project", "user"])
    def test_an_unknown_key_is_removed_and_the_others_stay(
        self, patch_config_paths: dict[str, Path], project: bool
    ) -> None:
        path = patch_config_paths["project" if project else "user"]
        path.write_text('"no.such_key" = "x"\nother_unknown = 1\n"review.max_file_size_bytes" = 5\n')

        assert unset_config("no.such_key", project=project) is True

        assert path.read_text() == 'other_unknown = 1\n"review.max_file_size_bytes" = 5\n'

    def test_an_unknown_key_that_is_only_in_the_other_file_is_refused(
        self, patch_config_paths: dict[str, Path]
    ) -> None:
        patch_config_paths["user"].write_text('"no.such_key" = "x"\n')

        with pytest.raises(KeyError, match="Unknown config key: no.such_key"):
            unset_config("no.such_key", project=True)

        assert patch_config_paths["user"].read_text() == '"no.such_key" = "x"\n'

    def test_a_known_key_that_is_not_set_is_not_an_error(
        self, patch_config_paths: dict[str, Path]
    ) -> None:
        assert unset_config("review.max_file_size_bytes") is False


class TestResolveConfigSource:
    """Test source resolution."""

    def test_default_source(self, patch_config_paths: dict[str, Path]) -> None:
        assert resolve_config_source("cwd") == "default"

    def test_user_source(self, patch_config_paths: dict[str, Path]) -> None:
        set_config("cwd", "/user/path")
        assert resolve_config_source("cwd") == "user"

    def test_project_source(self, patch_config_paths: dict[str, Path]) -> None:
        set_config("cwd", "/proj/path", project=True)
        assert resolve_config_source("cwd") == "project"

    def test_project_overrides_user_source(self, patch_config_paths: dict[str, Path]) -> None:
        set_config("cwd", "/user")
        set_config("cwd", "/project", project=True)
        assert resolve_config_source("cwd") == "project"

    def test_unknown_key_raises(self, patch_config_paths: dict[str, Path]) -> None:
        with pytest.raises(KeyError, match="Unknown config key"):
            resolve_config_source("fake_key")


class TestBoolConfigValues:
    """Bool coercion and typed reads (slice 932, pipeline.auto_memory)."""

    @pytest.mark.parametrize(
        ("raw", "expected"),
        [
            *[(s, True) for s in ["true", "True", "YES", "on", "1", "  true  ", "\tOn\n"]],
            *[(s, False) for s in ["false", "FALSE", "no", "Off", "0", " no "]],
        ],
    )
    def test_accepted_spellings(
        self, patch_config_paths: dict[str, Path], raw: str, expected: bool
    ) -> None:
        set_config("pipeline.auto_memory", raw)
        assert get_config("pipeline.auto_memory") is expected

    def test_invalid_spelling_raises_naming_key(self, patch_config_paths: dict[str, Path]) -> None:
        with pytest.raises(ValueError, match="pipeline.auto_memory must be a boolean"):
            set_config("pipeline.auto_memory", "maybe")

    def test_typed_read_returns_bool(self, patch_config_paths: dict[str, Path]) -> None:
        from squadron.config.manager import get_typed_config

        assert get_typed_config("pipeline.auto_memory", bool) is True
        set_config("pipeline.auto_memory", "off")
        assert get_typed_config("pipeline.auto_memory", bool) is False

    def test_typed_read_rejects_non_bool(self, patch_config_paths: dict[str, Path]) -> None:
        from squadron.config.manager import get_typed_config

        (patch_config_paths["user"]).write_text('"pipeline.auto_memory" = 1\n')
        with pytest.raises(ValueError, match="must be a boolean"):
            get_typed_config("pipeline.auto_memory", bool)

    def test_typed_read_returns_str_and_rejects_non_str(
        self, patch_config_paths: dict[str, Path]
    ) -> None:
        from squadron.config.manager import get_typed_config

        assert get_typed_config("pipeline.claude_settings", str) == ""
        set_config("pipeline.claude_settings", '{"sandbox":{}}')
        assert get_typed_config("pipeline.claude_settings", str) == '{"sandbox":{}}'
        (patch_config_paths["user"]).write_text('"pipeline.claude_settings" = 1\n')
        with pytest.raises(ValueError, match="must be a string"):
            get_typed_config("pipeline.claude_settings", str)


class TestCheckCommands:
    """``checks.commands``: only the project's committed file sets it (slice 204 D3)."""

    @pytest.fixture
    def repo(self, temp_git_repo: Path) -> Path:
        return temp_git_repo

    @staticmethod
    def _write(path: Path, text: str) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_unset_is_empty(self, repo: Path) -> None:
        assert read_check_commands(str(repo)) == []
        self._write(repo / ".gitignore", ".squadron.toml\n")
        self._write(repo / ".squadron.toml", "verbosity = 1\n")
        assert read_check_commands(str(repo)) == []

    def test_unset_outside_a_repository_is_empty(self, tmp_path: Path) -> None:
        assert read_check_commands(str(tmp_path)) == []

    def test_the_commands_in_order(self, repo: Path) -> None:
        self._write(
            repo / ".squadron.toml", '"checks.commands" = [\n  "ruff check",\n  "pytest -q",\n]\n'
        )
        assert read_check_commands(str(repo)) == ["ruff check", "pytest -q"]

    @pytest.mark.parametrize("value", ['"pytest"', '["pytest", 3]', '["pytest", ""]', '["  "]', "true"])
    def test_another_value_is_refused_naming_key_and_file(self, repo: Path, value: str) -> None:
        path = self._write(repo / ".squadron.toml", f'"checks.commands" = {value}\n')
        with pytest.raises(ValueError, match="must be a list of non-empty strings") as caught:
            read_check_commands(str(repo))
        assert CHECKS_COMMANDS_KEY in str(caught.value)
        assert str(path.resolve()) in str(caught.value)

    @pytest.mark.parametrize("text", ['checks.commands = ["pytest"]\n', '[checks]\ncommands = ["a"]\n'])
    def test_a_key_without_quotes_is_refused(self, repo: Path, text: str) -> None:
        self._write(repo / ".squadron.toml", text)
        with pytest.raises(ValueError, match='write the key in quotes: "checks.commands"'):
            read_check_commands(str(repo))

    def test_a_file_that_is_not_toml_is_refused(self, repo: Path) -> None:
        path = self._write(repo / ".squadron.toml", '"checks.commands" = [\n')
        with pytest.raises(ValueError, match="cannot be read from") as caught:
            read_check_commands(str(repo))
        assert str(path.resolve()) in str(caught.value)

    def test_an_ignored_file_is_refused(self, repo: Path) -> None:
        self._write(repo / ".gitignore", ".squadron.toml\n")
        self._write(repo / ".squadron.toml", '"checks.commands" = ["pytest"]\n')
        with pytest.raises(ValueError, match="commit the file"):
            read_check_commands(str(repo))
        # git does not ignore a file it already tracks, whatever a pattern says.
        run_test_git(repo, "add", "-f", ".squadron.toml")
        assert read_check_commands(str(repo)) == ["pytest"]

    def test_the_user_file_is_refused(self, repo: Path, patch_config_paths: dict[str, Path]) -> None:
        self._write(patch_config_paths["user"], '"checks.commands" = ["pytest"]\n')
        with pytest.raises(ValueError, match="would run in every project") as caught:
            read_check_commands(str(repo))
        assert str(patch_config_paths["user"]) in str(caught.value)

    def test_git_that_cannot_answer_is_an_error(self, tmp_path: Path) -> None:
        self._write(tmp_path / ".squadron.toml", '"checks.commands" = ["pytest"]\n')
        with pytest.raises(ValueError, match="not a git repository"):
            read_check_commands(str(tmp_path))

    def test_the_config_command_lists_the_key_and_does_not_set_it(
        self, patch_config_paths: dict[str, Path]
    ) -> None:
        listed = CliRunner().invoke(app, ["config", "list"])
        assert listed.exit_code == 0
        assert CHECKS_COMMANDS_KEY in listed.output

        refused = CliRunner().invoke(app, ["config", "set", CHECKS_COMMANDS_KEY, "x"])
        assert refused.exit_code != 0
        assert "Unsupported config type" in refused.output
        assert not patch_config_paths["user"].exists()
