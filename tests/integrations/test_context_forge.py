"""Tests for ContextForgeClient — typed interface to cf CLI."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from squadron.integrations.context_forge import (
    ARCHITECTURE_DIR,
    ContextForgeClient,
    ContextForgeError,
    ContextForgeNotAvailable,
    architecture_doc_path,
)
from tests.fixtures.cf_adoption import fixture_text

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _mock_completed(stdout: str = "", stderr: str = "") -> MagicMock:
    """Build a mock CompletedProcess."""
    cp = MagicMock(spec=subprocess.CompletedProcess)
    cp.stdout = stdout
    cp.stderr = stderr
    cp.returncode = 0
    return cp


# ---------------------------------------------------------------------------
# T3 — Client core and is_available()
# ---------------------------------------------------------------------------


class TestIsAvailable:
    def test_is_available_true(self) -> None:
        with patch("subprocess.run", return_value=_mock_completed("cf 1.0.0")):
            assert ContextForgeClient().is_available() is True

    def test_is_available_false(self) -> None:
        with patch("subprocess.run", side_effect=FileNotFoundError):
            assert ContextForgeClient().is_available() is False


class TestRun:
    def test_run_cf_not_installed(self) -> None:
        with patch("subprocess.run", side_effect=FileNotFoundError):
            with pytest.raises(ContextForgeNotAvailable):
                ContextForgeClient()._run(["--version"])

    def test_run_cf_command_error(self) -> None:
        exc = subprocess.CalledProcessError(1, "cf", stderr="bad arg")
        with patch("subprocess.run", side_effect=exc):
            with pytest.raises(ContextForgeError, match="bad arg"):
                ContextForgeClient()._run(["bad", "command"])

    def test_json_error_envelope_is_read_into_message_and_code(self) -> None:
        """cf's `--json` refusal (0.19.30 review gate, #405) reads as text, with its code kept."""
        envelope = json.dumps(
            {
                "error": True,
                "code": "REVIEW_GATE_BLOCKED",
                "message": "Cannot build Phase 5: Task Breakdown: Slice 191 requires a slice "
                "review before proceeding — no review artifact found.",
                "suggestion": "Run the slice review first. Only the Project Manager can waive it.",
            }
        )
        exc = subprocess.CalledProcessError(1, "cf", stderr=envelope + "\n")
        with patch("subprocess.run", side_effect=exc):
            with pytest.raises(ContextForgeError) as raised:
                ContextForgeClient()._run(["build", "--json"])

        text = str(raised.value)
        assert raised.value.code == "REVIEW_GATE_BLOCKED"
        assert "Slice 191 requires a slice review" in text
        assert "Only the Project Manager can waive it." in text
        assert "REVIEW_GATE_BLOCKED" in text
        assert '"error"' not in text

    def test_envelope_without_a_suggestion(self) -> None:
        # Verbatim stderr of `cf config get no.such.key --json` (cf 0.19.30).
        envelope = '{"error":true,"code":"UNKNOWN","message":"Unknown config key: \\"no.such.key\\""}'
        exc = subprocess.CalledProcessError(1, "cf", stderr=envelope)
        with patch("subprocess.run", side_effect=exc):
            with pytest.raises(ContextForgeError, match='Unknown config key: "no.such.key"') as raised:
                ContextForgeClient()._run(["config", "get", "no.such.key", "--json"])
        assert raised.value.code == "UNKNOWN"

    def test_plain_stderr_has_no_code(self) -> None:
        exc = subprocess.CalledProcessError(1, "cf", stderr="bad arg")
        with patch("subprocess.run", side_effect=exc):
            with pytest.raises(ContextForgeError, match="bad arg") as raised:
                ContextForgeClient()._run(["bad"])
        assert raised.value.code is None

    def test_run_returns_stdout(self) -> None:
        with patch("subprocess.run", return_value=_mock_completed("hello")):
            assert ContextForgeClient()._run(["--version"]) == "hello"


class TestRunJson:
    def test_run_json_valid(self) -> None:
        payload = {"key": "value"}
        with patch("subprocess.run", return_value=_mock_completed(json.dumps(payload))):
            assert ContextForgeClient()._run_json(["get", "--json"]) == payload

    def test_run_json_invalid(self) -> None:
        with patch("subprocess.run", return_value=_mock_completed("not json")):
            with pytest.raises(ContextForgeError, match="invalid JSON"):
                ContextForgeClient()._run_json(["get", "--json"])


# ---------------------------------------------------------------------------
# T5 — list_slices()
# ---------------------------------------------------------------------------

_SLICES_JSON = {
    "entries": [
        {
            "index": 100,
            "name": "Project Setup",
            "designFile": "project-documents/user/slices/100-slice.project-setup.md",
            "status": "complete",
            "retroactive": False,
        },
        {
            "index": 101,
            "name": "SDK Agent Provider",
            "status": "complete",
            "retroactive": True,
        },
    ]
}


class TestListSlices:
    def test_list_slices_parses_entries(self) -> None:
        with patch("subprocess.run", return_value=_mock_completed(json.dumps(_SLICES_JSON))):
            slices = ContextForgeClient().list_slices()
            assert len(slices) == 2
            assert slices[0].index == 100
            assert slices[0].name == "Project Setup"
            assert slices[0].design_file == "project-documents/user/slices/100-slice.project-setup.md"
            assert slices[0].status == "complete"

    def test_list_slices_missing_design_file(self) -> None:
        with patch("subprocess.run", return_value=_mock_completed(json.dumps(_SLICES_JSON))):
            slices = ContextForgeClient().list_slices()
            assert slices[1].design_file is None

    def test_list_slices_reads_retroactive_flag(self) -> None:
        with patch("subprocess.run", return_value=_mock_completed(json.dumps(_SLICES_JSON))):
            slices = ContextForgeClient().list_slices()
        assert [s.retroactive for s in slices] == [False, True]

    def test_list_slices_missing_retroactive_raises(self) -> None:
        entries = {"entries": [{"index": 102, "name": "Old", "status": "complete"}]}
        with patch("subprocess.run", return_value=_mock_completed(json.dumps(entries))):
            with pytest.raises(ContextForgeError, match=r"102.*0\.19\.18"):
                ContextForgeClient().list_slices()

    def test_list_slices_empty(self) -> None:
        with patch(
            "subprocess.run",
            return_value=_mock_completed(json.dumps({"entries": []})),
        ):
            assert ContextForgeClient().list_slices() == []


# ---------------------------------------------------------------------------
# T7 — list_tasks()
# ---------------------------------------------------------------------------

_TASKS_JSON = [
    {"index": 100, "files": ["100-tasks.project-setup.md"], "completed": 3, "total": 5},
    {"index": 101, "completed": 0, "total": 0},
]


class TestListTasks:
    def test_list_tasks_parses_entries(self) -> None:
        with patch("subprocess.run", return_value=_mock_completed(json.dumps(_TASKS_JSON))):
            tasks = ContextForgeClient().list_tasks()
            assert len(tasks) == 2
            assert tasks[0].index == 100
            assert tasks[0].files == ["100-tasks.project-setup.md"]
            assert (tasks[0].completed, tasks[0].total) == (3, 5)

    def test_list_tasks_no_files(self) -> None:
        with patch("subprocess.run", return_value=_mock_completed(json.dumps(_TASKS_JSON))):
            tasks = ContextForgeClient().list_tasks()
            assert tasks[1].files == []

    def test_list_tasks_empty(self) -> None:
        with patch("subprocess.run", return_value=_mock_completed(json.dumps([]))):
            assert ContextForgeClient().list_tasks() == []


class TestListPlanArgument:
    """``plan`` passes through as cf's positional archIndex; unset, the
    command is unchanged."""

    @pytest.mark.parametrize(
        ("method", "payload", "plan", "expected"),
        [
            ("list_slices", {"entries": []}, None, ["cf", "list", "slices", "--json"]),
            ("list_slices", {"entries": []}, "900", ["cf", "list", "slices", "900", "--json"]),
            ("list_tasks", [], None, ["cf", "list", "tasks", "--json"]),
            ("list_tasks", [], "900", ["cf", "list", "tasks", "900", "--json"]),
        ],
    )
    def test_command_args(
        self, method: str, payload: object, plan: str | None, expected: list[str]
    ) -> None:
        with patch("subprocess.run", return_value=_mock_completed(json.dumps(payload))) as run:
            getattr(ContextForgeClient(), method)(plan)
        assert run.call_args.args[0] == expected


# ---------------------------------------------------------------------------
# T9 — get_project()
# ---------------------------------------------------------------------------

_PROJECT_JSON = {
    "name": "squadron",
    "fileArch": "100-arch.orchestration-v2",
    "fileSlicePlan": "100-slices.orchestration-v2",
    "developmentPhase": "Phase 6: Implementation",
    "fileSlice": "126-slice.context-forge-integration-layer",
}


class TestGetProject:
    def test_get_project_parses_fields(self) -> None:
        with patch(
            "subprocess.run",
            return_value=_mock_completed(json.dumps(_PROJECT_JSON)),
        ):
            info = ContextForgeClient().get_project()
            assert info.slice_plan == "100-slices.orchestration-v2"
            assert info.phase == "Phase 6: Implementation"
            # fileSlice="126-slice.context-forge-..." → slice="126"
            assert info.slice == "126"

    def test_get_project_slice_fallback_when_no_leading_digits(self) -> None:
        data = {**_PROJECT_JSON, "fileSlice": "custom-slice-name"}
        with patch(
            "subprocess.run",
            return_value=_mock_completed(json.dumps(data)),
        ):
            info = ContextForgeClient().get_project()
            # No leading digits → full stem returned as graceful fallback
            assert info.slice == "custom-slice-name"

    def test_get_project_slice_empty_when_no_fileSlice(self) -> None:
        data = {k: v for k, v in _PROJECT_JSON.items() if k != "fileSlice"}
        with patch(
            "subprocess.run",
            return_value=_mock_completed(json.dumps(data)),
        ):
            info = ContextForgeClient().get_project()
            assert info.slice == ""

    def test_get_project_arch_path_resolution(self) -> None:
        with patch(
            "subprocess.run",
            return_value=_mock_completed(json.dumps(_PROJECT_JSON)),
        ):
            info = ContextForgeClient().get_project()
            assert info.arch_file == (
                "project-documents/user/architecture/100-arch.orchestration-v2.md"
            )

    def test_get_project_arch_already_has_md(self) -> None:
        data = {**_PROJECT_JSON, "fileArch": "custom/path/arch.md"}
        with patch(
            "subprocess.run",
            return_value=_mock_completed(json.dumps(data)),
        ):
            info = ContextForgeClient().get_project()
            assert info.arch_file == "custom/path/arch.md"

    def test_get_project_bare_md_arch_gains_the_architecture_directory(self) -> None:
        data = {**_PROJECT_JSON, "fileArch": "100-arch.x.md"}
        with patch("subprocess.run", return_value=_mock_completed(json.dumps(data))):
            info = ContextForgeClient().get_project()
            assert info.arch_file == f"{ARCHITECTURE_DIR}/100-arch.x.md"


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("100-slices.x", f"{ARCHITECTURE_DIR}/100-slices.x.md"),
        ("100-slices.x.md", f"{ARCHITECTURE_DIR}/100-slices.x.md"),
        ("custom/path/plan.md", "custom/path/plan.md"),
        ("a/b", "a/b"),
        ("", ""),
    ],
)
def test_architecture_doc_path(value: str, expected: str) -> None:
    assert architecture_doc_path(value) == expected


#: Real ``cf config get git.integration_branch --json`` output, captured from
#: the CLI on a repo with the key unset. Description truncated for width; the
#: shape (key/value/source/description) is verbatim.
_CONFIG_UNSET_JSON = {
    "key": "git.integration_branch",
    "value": "",
    "source": "default",
    "description": "Optional long-lived integration branch that work branches "
    "fork from and merge into instead of main.",
}


class TestGetConfig:
    def test_get_config_returns_set_value(self) -> None:
        data = {**_CONFIG_UNSET_JSON, "value": "dev/erik", "source": "project"}
        with patch(
            "subprocess.run",
            return_value=_mock_completed(json.dumps(data)),
        ) as run_mock:
            value = ContextForgeClient().get_config("git.integration_branch")

        assert value == "dev/erik"
        argv = run_mock.call_args[0][0]
        assert argv == ["cf", "config", "get", "git.integration_branch", "--json"]

    def test_get_config_unset_key_returns_empty_string(self) -> None:
        """An optional key CF reports as source=default yields ""."""
        with patch(
            "subprocess.run",
            return_value=_mock_completed(json.dumps(_CONFIG_UNSET_JSON)),
        ):
            assert ContextForgeClient().get_config("git.integration_branch") == ""

    def test_get_config_null_value_returns_empty_string(self) -> None:
        data = {**_CONFIG_UNSET_JSON, "value": None}
        with patch(
            "subprocess.run",
            return_value=_mock_completed(json.dumps(data)),
        ):
            assert ContextForgeClient().get_config("git.integration_branch") == ""

    def test_get_config_missing_value_key_returns_empty_string(self) -> None:
        data = {k: v for k, v in _CONFIG_UNSET_JSON.items() if k != "value"}
        with patch(
            "subprocess.run",
            return_value=_mock_completed(json.dumps(data)),
        ):
            assert ContextForgeClient().get_config("git.integration_branch") == ""

    def test_get_config_stringifies_non_string_value(self) -> None:
        data = {**_CONFIG_UNSET_JSON, "key": "review.max_file_size_bytes", "value": 256000}
        with patch(
            "subprocess.run",
            return_value=_mock_completed(json.dumps(data)),
        ):
            assert ContextForgeClient().get_config("review.max_file_size_bytes") == "256000"

    def test_get_project_name_populated(self) -> None:
        with patch(
            "subprocess.run",
            return_value=_mock_completed(json.dumps(_PROJECT_JSON)),
        ):
            info = ContextForgeClient().get_project()
            assert info.name == "squadron"

    def test_get_project_name_falls_back_to_unknown_when_absent(self) -> None:
        data = {k: v for k, v in _PROJECT_JSON.items() if k != "name"}
        with patch(
            "subprocess.run",
            return_value=_mock_completed(json.dumps(data)),
        ):
            info = ContextForgeClient().get_project()
            assert info.name == "unknown"


class TestListWorktrees:
    _WORKTREES_JSON = {
        "worktrees": [
            {"name": "default", "worktreePath": "/work/squadron", "indexRange": [100, 959]},
            {"name": "pr", "worktreePath": "/work/squadron-pr"},
        ]
    }

    def test_parses_entries_and_asks_cf_for_json(self) -> None:
        with patch(
            "subprocess.run", return_value=_mock_completed(json.dumps(self._WORKTREES_JSON))
        ) as run:
            entries = ContextForgeClient().list_worktrees()

        assert run.call_args.args[0] == ["cf", "worktree", "list", "--json"]
        assert [(e.name, e.worktree_path) for e in entries] == [
            ("default", "/work/squadron"),
            ("pr", "/work/squadron-pr"),
        ]

    def test_cf_failure_raises_and_does_not_degrade_to_empty(self) -> None:
        exc = subprocess.CalledProcessError(1, "cf", stderr="boom")
        with patch("subprocess.run", side_effect=exc):
            with pytest.raises(ContextForgeError, match="boom"):
                ContextForgeClient().list_worktrees()

    def test_output_without_a_worktrees_list_raises(self) -> None:
        with patch("subprocess.run", return_value=_mock_completed(json.dumps({"other": 1}))):
            with pytest.raises(ContextForgeError, match="no 'worktrees' list"):
                ContextForgeClient().list_worktrees()

    @pytest.mark.parametrize("entry", [{"name": "pr"}, "not-a-dict"])
    def test_a_malformed_entry_raises_a_cf_error(self, entry: object) -> None:
        data = {"worktrees": [entry]}
        with patch("subprocess.run", return_value=_mock_completed(json.dumps(data))):
            with pytest.raises(ContextForgeError, match="no 'worktreePath'"):
                ContextForgeClient().list_worktrees()


class TestCfVersion:
    def test_reads_cf_version_once_per_client(self) -> None:
        client = ContextForgeClient()
        with patch("subprocess.run", return_value=_mock_completed("0.19.13\n")) as run:
            assert client.cf_version() == "0.19.13"
            assert client.cf_version() == "0.19.13"
        run.assert_called_once()
        assert run.call_args.args[0] == ["cf", "--version"]

    def test_empty_output_is_an_error(self) -> None:
        with patch("subprocess.run", return_value=_mock_completed("\n")):
            with pytest.raises(ContextForgeError, match="empty output"):
                ContextForgeClient().cf_version()

    def test_failed_read_is_an_error_not_none(self) -> None:
        err = subprocess.CalledProcessError(1, ["cf"], stderr="boom")
        with patch("subprocess.run", side_effect=err):
            with pytest.raises(ContextForgeError, match="boom"):
                ContextForgeClient().cf_version()


# ---------------------------------------------------------------------------
# 440 — cwd, timeout and run_report()
# ---------------------------------------------------------------------------


class TestCwdAndTimeout:
    def test_default_client_passes_no_cwd_or_timeout(self) -> None:
        with patch("subprocess.run", return_value=_mock_completed("ok")) as run:
            ContextForgeClient()._run(["--version"])
        assert run.call_args.kwargs["cwd"] is None
        assert run.call_args.kwargs["timeout"] is None

    def test_cwd_and_timeout_are_passed_through(self, tmp_path: Path) -> None:
        with patch("subprocess.run", return_value=_mock_completed("ok")) as run:
            ContextForgeClient(cwd=tmp_path, timeout_s=7)._run(["--version"])
        assert run.call_args.kwargs["cwd"] == tmp_path
        assert run.call_args.kwargs["timeout"] == 7

    @pytest.mark.skipif(sys.platform == "win32", reason="uses a shell-script fake cf")
    def test_slow_cf_raises_naming_command_and_timeout(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        fake_cf = tmp_path / "cf"
        fake_cf.write_text("#!/bin/sh\nsleep 5\n")
        fake_cf.chmod(0o755)
        monkeypatch.setenv("PATH", f"{tmp_path}{os.pathsep}{os.environ['PATH']}")
        with pytest.raises(ContextForgeError, match=r"cf slow command.*1s"):
            ContextForgeClient(timeout_s=1)._run(["slow", "command"])


class TestRunReport:
    def test_exit_zero_returns_object(self) -> None:
        stdout = fixture_text("detect-brownfield")
        with patch("subprocess.run", return_value=_mock_completed(stdout)):
            report = ContextForgeClient().run_report(["detect", "--json"])
        assert report["outcome"] == "brownfield"

    def test_exit_one_with_envelope_returns_envelope(self) -> None:
        completed = _mock_completed(fixture_text("detect-error-path-not-found"))
        completed.returncode = 1
        with patch("subprocess.run", return_value=completed) as run:
            report = ContextForgeClient().run_report(["detect", "--json"])
        assert run.call_args.kwargs["check"] is False
        assert report["error"]["code"] == "path-not-found"

    def test_exit_one_with_garbage_raises_with_stderr(self) -> None:
        completed = _mock_completed("garbage", stderr="boom on stderr")
        completed.returncode = 1
        with patch("subprocess.run", return_value=completed):
            with pytest.raises(ContextForgeError, match="boom on stderr"):
                ContextForgeClient().run_report(["detect", "--json"])

    def test_other_exit_code_raises_even_with_valid_json(self) -> None:
        completed = _mock_completed(fixture_text("detect-brownfield"), stderr="crashed")
        completed.returncode = 2
        with patch("subprocess.run", return_value=completed):
            with pytest.raises(ContextForgeError, match="exit 2.*crashed"):
                ContextForgeClient().run_report(["detect", "--json"])

    def test_json_array_raises(self) -> None:
        with patch("subprocess.run", return_value=_mock_completed("[]")):
            with pytest.raises(ContextForgeError, match="not a JSON object"):
                ContextForgeClient().run_report(["detect", "--json"])

    def test_cf_missing_raises_not_available(self) -> None:
        with patch("subprocess.run", side_effect=FileNotFoundError):
            with pytest.raises(ContextForgeNotAvailable):
                ContextForgeClient().run_report(["detect", "--json"])
