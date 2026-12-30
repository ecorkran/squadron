"""sq runs list and sq runs wait (slice 199).

HOME is a per-test temp dir (tests/conftest.py), so ``StateManager()`` writes under it;
project pipelines are read from the temp cwd.
"""

from __future__ import annotations

import json
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from typer.testing import CliRunner, Result

from squadron.cli.app import app
from squadron.cli.commands import runs
from squadron.pipeline.background_review import BackgroundReviewStore, PostState, ReviewType
from squadron.pipeline.control_params import RUN_UNTIL
from squadron.pipeline.executor import ExecutionStatus
from squadron.pipeline.loader import project_pipelines_dir
from squadron.pipeline.pause_kind import CheckpointKind
from squadron.pipeline.run_liveness import RunLiveness
from squadron.pipeline.run_log import run_log_path
from squadron.pipeline.run_prune import parse_duration
from squadron.pipeline.run_wait import WAIT_EXIT_CODES, WaitOutcome, WaitResult, orphaned_message
from squadron.pipeline.state import StateManager
from squadron.review.git_utils import checkout_root
from tests.conftest import run_test_git
from tests.pipeline.liveness_support import exited_pid
from tests.pipeline.pause_support import paused_run
from tests.pipeline.review_record_support import (
    damage,
    make_completed,
    make_failed,
    make_live,
    make_orphaned,
    make_stale,
    review_record,
    saved,
)
from tests.pipeline.run_listing_support import (
    STEP_NAMES,
    begin,
    begin_owned,
    completed_batch_run,
    end,
    fail_at,
    mixed_records,
    pause_at,
    write_batch_pipeline,
    write_report,
    write_step_pipeline,
)


@pytest.fixture
def sm(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> StateManager:
    monkeypatch.chdir(tmp_path)
    pipelines = tmp_path / "project-documents/user/pipelines"
    write_step_pipeline(pipelines, "steps")
    write_batch_pipeline(pipelines, "batch")
    return StateManager()


def _invoke(*args: str) -> str:
    result = CliRunner().invoke(app, ["runs", *args])
    assert result.exit_code == 0, result.output
    return " ".join(result.output.split())


class TestRunsList:
    def test_shows_resumable_runs(self, sm: StateManager) -> None:
        paused = begin(sm, "steps")
        pause_at(sm, paused, STEP_NAMES[1], done=[STEP_NAMES[0]])
        batch = completed_batch_run(sm, "batch")

        out = _invoke("list")

        assert paused in out and STEP_NAMES[1] in out
        assert batch in out and "3 items in slices (1 accept)" in out
        assert "Resume a step:" in out

    def test_empty_result_exits_zero(self, sm: StateManager) -> None:
        assert "No running or resumable runs. Use --all to include completed runs." in _invoke("list")

    def test_running_is_default_and_all_adds_completed(self, sm: StateManager) -> None:
        running = begin(sm, "steps")
        done = begin(sm, "steps")
        end(sm, done, ExecutionStatus.COMPLETED)

        out = _invoke("list")
        assert running in out and done not in out
        out = _invoke("list", "--all")
        assert running in out and done in out

    def test_unavailable_pipelines_summarised_once_and_detailed_under_v(self, sm: StateManager) -> None:
        for name in ("gone-a", "gone-a", "gone-b"):
            pause_at(sm, begin(sm, name), "design-0")

        quiet = CliRunner().invoke(app, ["runs", "list"])
        verbose = CliRunner().invoke(app, ["runs", "list", "-v"])

        summary = (
            "3 runs reference 2 unavailable pipelines "
            "(-v for details; sq runs prune --status unavailable removes them)."
        )
        assert quiet.exit_code == 0
        assert quiet.stderr.splitlines() == [summary]
        assert "unavailable:" not in quiet.output
        details = verbose.stderr.splitlines()
        assert details[0] == summary
        assert [line.split(":")[0] for line in details[1:]] == ["  gone-a", "  gone-b"]

    def test_no_summary_line_when_every_pipeline_loads(self, sm: StateManager) -> None:
        pause_at(sm, begin(sm, "steps"), STEP_NAMES[0])

        result = CliRunner().invoke(app, ["runs", "list"])

        assert result.stderr == ""

    def test_pipeline_filter(self, sm: StateManager) -> None:
        paused = begin(sm, "steps")
        pause_at(sm, paused, STEP_NAMES[0])
        batch = completed_batch_run(sm, "batch")

        out = _invoke("list", "--pipeline", "BATCH")

        assert batch in out
        assert paused not in out


class TestRunsListJson:
    def _list_json(self, *args: str) -> list[dict[str, object]]:
        result = CliRunner().invoke(app, ["runs", "list", "--json", *args])
        assert result.exit_code == 0, result.output
        return json.loads(result.stdout)

    def test_paused_run_entry(self, sm: StateManager) -> None:
        run_id = sm.init_run("steps", {"slice": "199"}, working_directory=str(Path.cwd()))
        pause_at(sm, run_id, STEP_NAMES[1], done=[STEP_NAMES[0]])

        [entry] = self._list_json()

        assert set(entry) == {
            "run_id",
            "pipeline",
            "params",
            "status",
            "started_at",
            "active_step",
            "liveness",
            "working_directory",
            "project_root",
            "log_path",
            "checkpoint",
            "kind",
            "review",
            "resume_options",
            "unfinished_pause",
            "untrusted_text",
        }
        assert (entry["kind"], entry["review"]) == ("run", None)
        assert entry["run_id"] == run_id
        assert entry["pipeline"] == "steps"
        assert entry["params"] == {"slice": "199"}
        assert isinstance(entry["started_at"], str) and entry["started_at"]
        assert entry["active_step"] is None  # set only while a run is running
        assert entry["liveness"] is None  # judged only for a running run
        assert entry["status"] == ExecutionStatus.PAUSED.value
        assert entry["working_directory"] == str(Path.cwd())
        assert entry["project_root"] is None  # this record holds none
        assert entry["log_path"] is None  # never in the background
        checkpoint = entry["checkpoint"]
        assert isinstance(checkpoint, dict)
        assert checkpoint["step"] == STEP_NAMES[1]  # type: ignore[index]

    def test_running_run_without_an_owner_is_unowned(self, sm: StateManager) -> None:
        """A prompt-only or pre-owner run says `running` but has no process to check."""
        begin(sm, "steps")

        [entry] = self._list_json()

        assert entry["liveness"] == RunLiveness.UNOWNED.value

    def test_running_run_owned_by_a_live_process_is_live(self, sm: StateManager) -> None:
        begin_owned(sm, "steps", os.getpid())

        [entry] = self._list_json()

        assert entry["liveness"] == RunLiveness.LIVE.value

    def test_running_run_whose_process_exited_is_orphaned(self, sm: StateManager) -> None:
        begin_owned(sm, "steps", exited_pid())

        [entry] = self._list_json()

        assert entry["liveness"] == RunLiveness.ORPHANED.value

    def test_run_without_a_directory_lists_null(self, sm: StateManager) -> None:
        run_id = begin(sm, "steps")

        [entry] = self._list_json()

        assert entry["run_id"] == run_id
        assert entry["working_directory"] is None
        assert entry["checkpoint"] is None

    def test_honors_all_and_pipeline(self, sm: StateManager) -> None:
        done = begin(sm, "steps")
        end(sm, done, ExecutionStatus.COMPLETED)
        batch = completed_batch_run(sm, "batch")

        assert [e["run_id"] for e in self._list_json()] == [batch]
        assert done in [e["run_id"] for e in self._list_json("--all")]
        assert [e["run_id"] for e in self._list_json("--all", "--pipeline", "steps")] == [done]

    def test_the_recorded_log_path_is_shown(self, sm: StateManager) -> None:
        pause_at(sm, sm.init_run("steps", {}, log_path="/runs/x.log"), STEP_NAMES[0])

        [entry] = self._list_json()

        assert entry["log_path"] == "/runs/x.log"

    def test_the_recorded_project_root_is_shown(self, sm: StateManager, tmp_path: Path) -> None:
        pause_at(sm, sm.init_run("steps", {}, project_root=str(tmp_path)), STEP_NAMES[0])

        [entry] = self._list_json()

        assert entry["project_root"] == str(tmp_path)

    def _saved_as(self, sm: StateManager, run_id: str, **changes: object) -> str:
        """Rewrite fields of a saved run, as a process that died leaves them."""
        path = sm.runs_dir / f"{run_id}.json"
        path.write_text(json.dumps(json.loads(path.read_text()) | changes))
        return run_id

    def _one_of_each(self, sm: StateManager) -> dict[str, str]:
        """Runs by the way they stopped; the values are their ids."""
        ids = {
            "paused": begin(sm, "steps"),
            "failed": begin(sm, "steps"),
            "until": begin(sm, "steps", {RUN_UNTIL: "removed"}),
            "orphaned": begin_owned(sm, "steps", exited_pid()),
        }
        fail_at(sm, ids["failed"], STEP_NAMES[0])
        fail_at(sm, ids["until"], STEP_NAMES[0])
        for name in ("paused", "orphaned"):
            pause_at(sm, ids[name], STEP_NAMES[1], done=[STEP_NAMES[0]])
        self._saved_as(sm, ids["orphaned"], status="running")
        return ids | {"batch": completed_batch_run(sm, "batch")}

    def test_an_entry_agrees_with_wait_about_how_a_run_continues(self, sm: StateManager) -> None:
        ids = self._one_of_each(sm)
        entries = {entry["run_id"]: entry for entry in self._list_json()}

        for name, run_id in ids.items():
            waited = CliRunner().invoke(app, ["runs", "wait", run_id, "--json", "--timeout", "0"])
            document = json.loads(waited.stdout)
            for key in ("kind", "resume_options", "checkpoint", "unfinished_pause"):
                assert entries[run_id][key] == document[key], (name, key)
            listed_text = entries[run_id]["untrusted_text"]
            assert isinstance(listed_text, list)
            left_out = set(document["untrusted_text"]) - set(listed_text)  # type: ignore[arg-type]
            assert left_out == {
                "failure.message",
                "failure.agent_text",
                "checks.error",
                "checks.commands",
            }

        offered = {name: entries[run_id]["resume_options"] for name, run_id in ids.items()}
        assert offered.pop("until") is None
        assert all(offered.values())
        assert entries[ids["orphaned"]]["unfinished_pause"] is not None

    def test_empty_listing_is_an_empty_array(self, sm: StateManager) -> None:
        assert self._list_json() == []


class TestRunsListProject:
    """``sq runs list --project DIR`` (slice 481 D7)."""

    def _list(self, project: Path, *args: str) -> Result:
        return CliRunner().invoke(app, ["runs", "list", "--project", str(project), *args])

    def _listed(self, project: Path, *args: str) -> set[object]:
        result = self._list(project, "--json", *args)
        assert result.exit_code == 0, result.output
        return {entry["run_id"] for entry in json.loads(result.stdout)}

    def _paused_in(self, sm: StateManager, directory: Path, *, older: bool = False) -> str:
        """A paused run started in *directory*; an *older* record has no project root."""
        root = None if older else str(checkout_root(directory))
        run_id = sm.init_run("steps", {}, working_directory=str(directory), project_root=root)
        pause_at(sm, run_id, STEP_NAMES[0])
        return run_id

    @pytest.mark.parametrize("older", [False, True])
    def test_a_checkout_a_subdirectory_and_a_symlink_list_the_same_runs(
        self, sm: StateManager, temp_git_repo: Path, tmp_path: Path, older: bool
    ) -> None:
        subdirectory = temp_git_repo / "sub"
        subdirectory.mkdir()
        link = tmp_path / "link"
        link.symlink_to(temp_git_repo)
        worktree = temp_git_repo / "trees" / "other"  # inside the checkout, but not part of it
        run_test_git(temp_git_repo, "worktree", "add", "-q", "-b", "other", str(worktree))
        in_checkout = {
            self._paused_in(sm, temp_git_repo, older=older),
            self._paused_in(sm, subdirectory, older=older),
        }
        in_worktree = self._paused_in(sm, worktree, older=older)

        for project in (temp_git_repo, subdirectory, link):
            assert self._listed(project) == in_checkout
        assert self._listed(worktree) == {in_worktree}

    def test_an_older_record_whose_directory_is_gone_is_left_out_and_counted(
        self, sm: StateManager, temp_git_repo: Path, tmp_path: Path
    ) -> None:
        write_step_pipeline(project_pipelines_dir(temp_git_repo), "steps")
        listed = self._paused_in(sm, temp_git_repo)
        gone = sm.init_run("steps", {}, working_directory=str(tmp_path / "gone"))
        pause_at(sm, gone, STEP_NAMES[0])

        result = self._list(temp_git_repo, "--json")

        assert [entry["run_id"] for entry in json.loads(result.stdout)] == [listed]
        [line] = result.stderr.splitlines()
        assert line.startswith("1 run was left out")

    def test_a_run_outside_any_repository_is_found_with_its_directory(
        self, sm: StateManager, temp_git_repo: Path, tmp_path: Path
    ) -> None:
        plain = tmp_path / "plain"
        plain.mkdir()
        run_id = self._paused_in(sm, plain)

        assert self._listed(plain) == {run_id}
        assert self._listed(temp_git_repo) == set()

    def test_it_combines_with_all_and_pipeline_and_filters_the_table(
        self, sm: StateManager, temp_git_repo: Path
    ) -> None:
        paused = self._paused_in(sm, temp_git_repo)
        done = sm.init_run("batch", {}, project_root=str(temp_git_repo.resolve()))
        end(sm, done, ExecutionStatus.COMPLETED)
        elsewhere = self._paused_in(sm, Path.cwd())

        assert self._listed(temp_git_repo, "--all") == {paused, done}
        assert self._listed(temp_git_repo, "--all", "--pipeline", "steps") == {paused}
        table = self._list(temp_git_repo).stdout
        assert paused in table and elsewhere not in table

    def test_a_missing_directory_is_a_usage_error(self, sm: StateManager, tmp_path: Path) -> None:
        assert self._list(tmp_path / "missing").exit_code == 2

    def test_without_git_it_is_an_error(
        self, sm: StateManager, temp_git_repo: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("PATH", "")

        result = self._list(temp_git_repo, "--json")

        assert result.exit_code == 1
        assert result.stdout == ""
        assert "git cannot be run" in result.stderr


class TestRunsListKind:
    """``sq runs list --kind`` (slice 484 D8)."""

    @pytest.fixture
    def store(self, sm: StateManager) -> BackgroundReviewStore:
        return BackgroundReviewStore()

    @pytest.fixture
    def ids(
        self, sm: StateManager, store: BackgroundReviewStore, temp_git_repo: Path
    ) -> dict[str, str]:
        """A paused run, and a live and a completed review; the live one in the repository."""
        paused = begin(sm, "steps")
        pause_at(sm, paused, STEP_NAMES[0])
        here = review_record(store, project_root=str(checkout_root(temp_git_repo)))
        return {
            "paused": paused,
            "live": make_live(store, here)[0],
            "completed": make_completed(store, review_record(store, target="485")),
        }

    def _list(self, *args: str) -> Result:
        result = CliRunner().invoke(app, ["runs", "list", *args])
        assert result.exit_code == 0, result.output
        return result

    def _entries(self, *args: str) -> list[dict[str, object]]:
        return json.loads(self._list("--json", *args).stdout)

    def _names(self, ids: dict[str, str], *args: str) -> list[str]:
        names = {run_id: name for name, run_id in ids.items()}
        return [names[str(entry["run_id"])] for entry in self._entries(*args)]

    def test_json_without_kind_has_no_review_and_says_nothing(self, ids: dict[str, str]) -> None:
        result = self._list("--json")

        assert [entry["run_id"] for entry in json.loads(result.stdout)] == [ids["paused"]]
        assert result.stderr == ""

    def test_the_table_without_kind_adds_one_line_on_stderr(self, ids: dict[str, str]) -> None:
        result = self._list()

        assert ids["paused"] in result.stdout
        assert ids["live"] not in result.stdout
        assert result.stderr.splitlines() == ["1 review is not listed: add --kind all."]
        everything = self._list("--all").stderr.splitlines()
        assert everything == ["2 reviews are not listed: add --kind all."]

    def test_the_table_without_reviews_or_with_a_pipeline_adds_no_line(
        self, sm: StateManager, ids: dict[str, str], store: BackgroundReviewStore
    ) -> None:
        assert self._list("--pipeline", "steps").stderr == ""
        for path in store.records_dir.glob("*.json"):
            path.unlink()
        assert self._list().stderr == ""

    @pytest.mark.parametrize(
        ("args", "expected"),
        [
            (("--kind", "run"), ["paused"]),
            (("--kind", "review"), ["live"]),
            (("--kind", "review", "--all"), ["completed", "live"]),
            (("--kind", "all"), ["live", "paused"]),
            (("--kind", "all", "--all"), ["completed", "live", "paused"]),
            (("--kind", "all", "--pipeline", "steps"), ["paused"]),
            (("--kind", "review", "--all", "--pipeline", "steps"), []),
        ],
    )
    def test_each_kind_with_the_filters_newest_first(
        self, ids: dict[str, str], args: tuple[str, ...], expected: list[str]
    ) -> None:
        assert self._names(ids, *args) == expected

    def test_a_project_has_its_own_reviews(
        self, ids: dict[str, str], store: BackgroundReviewStore, temp_git_repo: Path
    ) -> None:
        make_failed(store, review_record(store, target="486", project_root=None))

        result = self._list("--kind", "all", "--all", "--json", "--project", str(temp_git_repo))

        assert [entry["run_id"] for entry in json.loads(result.stdout)] == [ids["live"]]
        [line] = result.stderr.splitlines()
        # The paused run was recorded without a directory, so it cannot be placed either.
        assert line.startswith("1 run and 1 review were left out: no project root is recorded")

    def test_the_entry_of_a_review(self, store: BackgroundReviewStore) -> None:
        record = review_record(store, ReviewType.TASKS, "484", working_directory="/work/app/sub")
        run_id = make_completed(
            store, record, saved("/r/1.md", "CONCERNS"), saved("/r/2.md", "FAIL"), saved("/r/3.md")
        )

        [entry] = self._entries("--kind", "review", "--all")

        assert entry == {
            "kind": "review",
            "review": {
                "type": "tasks",
                "target": "484",
                "model": "opus",
                "post": None,
                "verdict": "FAIL",
            },
            "run_id": run_id,
            "pipeline": None,
            "params": None,
            "status": "completed",
            "started_at": record.started_at.isoformat(),
            "active_step": None,
            "liveness": None,
            "working_directory": "/work/app/sub",
            "project_root": "/work/app",
            "log_path": record.log_path,
            "checkpoint": None,
            "resume_options": None,
            "unfinished_pause": None,
            "untrusted_text": [],
        }

    def test_a_running_review_has_no_verdict_yet(self, ids: dict[str, str]) -> None:
        [entry] = self._entries("--kind", "review")

        review = entry["review"]
        assert isinstance(review, dict) and review["verdict"] is None
        assert (entry["status"], entry["liveness"]) == ("running", "live")

    def test_the_table_names_the_type_and_the_target(
        self, store: BackgroundReviewStore, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("COLUMNS", "200")
        run_id = make_orphaned(store, review_record(store, ReviewType.ARCH, "480"))

        result = self._list("--kind", "review")

        [row] = [line for line in result.stdout.splitlines() if run_id in line]
        assert row.split()[1:5] == ["review", "arch", "480", "orphaned"]
        assert "Resume a step" not in result.stdout
        assert result.stderr == ""

    @pytest.mark.parametrize(
        ("kind", "text"),
        [
            ("review", "No running or failed reviews. Use --all to include completed reviews."),
            ("all", "No running or resumable runs, and no running or failed reviews."),
        ],
    )
    def test_an_empty_table_names_the_kind(self, sm: StateManager, kind: str, text: str) -> None:
        assert text in " ".join(self._list("--kind", kind).stdout.split())

    def test_a_damaged_review_does_not_hide_the_rest(
        self, ids: dict[str, str], store: BackgroundReviewStore, caplog: pytest.LogCaptureFixture
    ) -> None:
        damage(store, ids["completed"])

        assert self._names(ids, "--kind", "all", "--all") == ["live", "paused"]
        assert f"{ids['completed']}.json" in caplog.text

    def test_a_damaged_review_is_not_mentioned_in_a_list_of_runs(
        self, ids: dict[str, str], store: BackgroundReviewStore, caplog: pytest.LogCaptureFixture
    ) -> None:
        damage(store, ids["completed"])
        damage(store, ids["live"])

        assert self._list().stderr == "" and caplog.text == ""


class TestRunsGroup:
    def test_bare_group_prints_help(self) -> None:
        result = CliRunner().invoke(app, ["runs"])
        assert "list" in result.output


class TestRunsWait:
    @pytest.mark.parametrize("outcome", list(WaitOutcome))
    def test_every_outcome_maps_to_its_exit_code(
        self, sm: StateManager, monkeypatch: pytest.MonkeyPatch, outcome: WaitOutcome
    ) -> None:
        run_id = begin(sm, "steps")
        end(sm, run_id, ExecutionStatus.COMPLETED)
        state = sm.load(run_id)

        def fake_wait(*_args: object, **_kwargs: object) -> WaitResult:
            return WaitResult(outcome, state)

        monkeypatch.setattr(runs, "wait_for_run", fake_wait)

        result = CliRunner().invoke(app, ["runs", "wait", run_id])

        assert result.exit_code == WAIT_EXIT_CODES[outcome]
        stderr_line = f"sq runs wait: run {run_id} {outcome}"
        if outcome is WaitOutcome.ORPHANED:
            stderr_line = orphaned_message(run_id, state)
        assert (stderr_line in result.stderr) is (outcome is not WaitOutcome.COMPLETED)

    def test_after_skips_a_pause_the_caller_already_saw(self, sm: StateManager) -> None:
        run_id = begin(sm, "steps")
        end(sm, run_id, ExecutionStatus.PAUSED)
        seen = sm.load(run_id).updated_at.isoformat()

        result = CliRunner().invoke(app, ["runs", "wait", run_id, "--timeout", "0", "--after", seen])

        assert result.exit_code == WAIT_EXIT_CODES[WaitOutcome.TIMED_OUT]

    def test_after_rejects_a_time_that_is_not_iso_8601(self, sm: StateManager) -> None:
        run_id = begin(sm, "steps")

        result = CliRunner().invoke(app, ["runs", "wait", run_id, "--after", "yesterday"])

        assert result.exit_code == 2

    def test_json_names_the_liveness_of_a_run_still_running(self, sm: StateManager) -> None:
        run_id = begin(sm, "steps")

        result = CliRunner().invoke(app, ["runs", "wait", run_id, "--timeout", "0", "--json"])

        assert json.loads(result.stdout)["liveness"] == "unowned"

    def test_a_projects_own_pipeline_is_found_from_another_directory(
        self, sm: StateManager, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        run_id, _ = paused_run(sm, CheckpointKind.LOOP_EXHAUSTED)
        (tmp_path / "elsewhere").mkdir()
        monkeypatch.chdir(tmp_path / "elsewhere")

        result = CliRunner().invoke(app, ["runs", "wait", run_id, "--timeout", "0", "--json"])

        assert json.loads(result.stdout)["checkpoint"]["max_rounds"] == 2
        assert result.stderr == f"sq runs wait: run {run_id} paused\n"

    def test_orphaned_run_exits_8_naming_the_process(self, sm: StateManager) -> None:
        pid = exited_pid()
        run_id = begin_owned(sm, "steps", pid)

        result = CliRunner().invoke(app, ["runs", "wait", run_id])

        assert result.exit_code == 8
        assert f"sq runs wait: run {run_id} orphaned (process {pid} gone)" in result.stderr

    def test_completed_run_prints_status_and_exits_zero(self, sm: StateManager) -> None:
        run_id = begin(sm, "steps")
        end(sm, run_id, ExecutionStatus.COMPLETED)

        result = CliRunner().invoke(app, ["runs", "wait", run_id])

        assert result.exit_code == 0, result.output
        assert "Run Status" in result.stdout
        assert run_id in result.stdout

    def test_missing_run_exits_not_found(self, sm: StateManager) -> None:
        result = CliRunner().invoke(app, ["runs", "wait", "no-such-run"])

        assert result.exit_code == WAIT_EXIT_CODES[WaitOutcome.NOT_FOUND]
        assert "sq runs wait: run no-such-run not_found" in result.stderr


class TestRunsWaitForAReview:
    """``sq runs wait`` with the id of a background review (484 D7)."""

    @pytest.fixture
    def store(self, sm: StateManager) -> BackgroundReviewStore:
        return BackgroundReviewStore()

    def _wait(self, run_id: str, *args: str) -> Result:
        return CliRunner().invoke(app, ["runs", "wait", run_id, *args])

    def test_a_completed_review_exits_0_whatever_its_verdict(
        self, store: BackgroundReviewStore
    ) -> None:
        run_id = make_completed(store, None, saved("/r/a.md", "FAIL", fail=1))

        result = self._wait(run_id, "--json")

        assert (result.exit_code, result.stderr) == (0, "")
        document = json.loads(result.stdout)
        assert (document["kind"], document["outcome"]) == ("review", "completed")
        assert document["reviews"][0]["verdict"] == "FAIL"

    def test_a_failed_review_exits_1_and_is_called_a_review(self, store: BackgroundReviewStore) -> None:
        run_id = make_failed(store, kind="no_verdict")

        result = self._wait(run_id)

        assert result.exit_code == 1
        assert f"sq runs wait: review {run_id} failed" in result.stderr
        assert "run " not in result.stderr

    def test_a_live_review_times_out(self, store: BackgroundReviewStore) -> None:
        run_id, _ = make_live(store)

        result = self._wait(run_id, "--timeout", "0", "--json")

        assert result.exit_code == 4
        document = json.loads(result.stdout)
        assert (document["status"], document["liveness"]) == ("running", "live")

    def test_an_orphaned_review_exits_8_with_the_files_saved_so_far(
        self, store: BackgroundReviewStore
    ) -> None:
        run_id = make_orphaned(store, None, saved("/r/a.md"))

        result = self._wait(run_id, "--json")

        assert result.exit_code == 8
        assert [entry["path"] for entry in json.loads(result.stdout)["reviews"]] == ["/r/a.md"]
        assert f"sq runs wait: review {run_id} orphaned (process " in result.stderr

    def test_a_damaged_review_exits_6_with_two_keys(self, store: BackgroundReviewStore) -> None:
        run_id = make_completed(store)
        damage(store, run_id)

        result = self._wait(run_id, "--json")

        assert result.exit_code == 6
        assert json.loads(result.stdout) == {"run_id": run_id, "outcome": "unreadable"}
        assert f"review {run_id} unreadable" in result.stderr

    def test_a_damaged_run_and_an_unknown_id_are_reported_as_runs(self, sm: StateManager) -> None:
        run_id = begin(sm, "steps")
        (sm.runs_dir / f"{run_id}.json").write_text("{not json")

        damaged = self._wait(run_id, "--json")
        unknown = self._wait("no-such-id", "--json")

        assert (damaged.exit_code, unknown.exit_code) == (6, 5)
        assert json.loads(damaged.stdout) == {"run_id": run_id, "outcome": "unreadable"}
        assert json.loads(unknown.stdout) == {"run_id": "no-such-id", "outcome": "not_found"}
        assert "run no-such-id not_found" in unknown.stderr

    def test_the_panel_names_what_was_reviewed_saved_and_posted(
        self, store: BackgroundReviewStore
    ) -> None:
        record = review_record(store, ReviewType.PR, "github.com/o/r#7", post=PostState.POSTED)
        run_id = make_completed(store, record, saved("/r/a.md", "CONCERNS", concern=1))

        out = " ".join(self._wait(run_id).stdout.split())

        for text in (run_id, "pr", "github.com/o/r#7", "opus", "completed", "posted"):
            assert text in out
        assert "/r/a.md (CONCERNS)" in out

    def test_markup_in_a_failure_message_is_printed_as_it_is(
        self, store: BackgroundReviewStore
    ) -> None:
        run_id = make_failed(store, kind=None, message="bad [red]tag[/red] and [/bold]")

        result = self._wait(run_id)

        assert result.exit_code == 1
        assert "bad [red]tag[/red] and [/bold]" in result.stdout

    def test_reading_creates_no_records_directory(self, store: BackgroundReviewStore) -> None:
        self._wait("no-such-id")

        assert not store.records_dir.exists()


# ---------------------------------------------------------------------------
# sq runs prune (slice 174 D9)
# ---------------------------------------------------------------------------


def _prune(*args: str) -> Result:
    return CliRunner().invoke(app, ["runs", "prune", *args])


def _files(sm: StateManager) -> set[str]:
    return {p.name for p in sm.runs_dir.iterdir()}


class TestRunsPrune:
    def test_preview_deletes_nothing(self, sm: StateManager) -> None:
        failed = begin(sm, "steps")
        end(sm, failed, ExecutionStatus.FAILED)
        before = _files(sm)

        result = _prune()

        assert result.exit_code == 0, result.output
        assert failed in result.stdout
        assert "1 run(s) would be removed. Re-run with --yes to delete." in result.stdout
        assert _files(sm) == before

    def test_yes_deletes_exactly_the_previewed_runs_and_reports(self, sm: StateManager) -> None:
        failed = begin(sm, "batch", {"plan": "180"})
        write_report(sm, "batch", failed, mixed_records())
        end(sm, failed, ExecutionStatus.FAILED)
        paused = begin(sm, "steps")
        pause_at(sm, paused, STEP_NAMES[0])
        preview = _prune()

        result = _prune("--yes")

        assert result.exit_code == 0, result.output
        assert "Removed 1 run(s)." in result.stdout
        assert failed in preview.stdout and paused not in preview.stdout
        assert not any(name.startswith(failed) for name in _files(sm))
        assert f"{paused}.json" in _files(sm)

    def test_a_log_that_cannot_be_deleted_exits_1(self, sm: StateManager) -> None:
        failed = begin(sm, "steps")
        end(sm, failed, ExecutionStatus.FAILED)
        run_log_path(sm.runs_dir, failed).mkdir()  # unlink() of a directory is an OSError

        result = _prune("--yes")

        assert result.exit_code == 1
        assert "Removed 0 run(s)." in result.stdout

    def test_preview_labels_stale_and_unowned(self, sm: StateManager) -> None:
        stale = begin_owned(sm, "steps", os.getpid())
        state = sm.load(stale)
        state.heartbeat_at = datetime(2020, 1, 1, tzinfo=UTC)
        sm._save(state)  # pyright: ignore[reportPrivateUsage]
        unowned = begin(sm, "steps")

        stale_out = " ".join(_prune("--status", "stale").stdout.split())
        unowned_out = " ".join(_prune("--status", "unowned").stdout.split())

        assert f"{stale} steps running stale" in stale_out
        assert f"{unowned} steps running unowned" in unowned_out
        assert unowned not in stale_out and stale not in unowned_out

    def test_paused_only_by_name_or_status(self, sm: StateManager) -> None:
        paused = begin(sm, "steps")
        pause_at(sm, paused, STEP_NAMES[0])

        assert paused not in _prune().stdout
        assert paused in _prune(paused).stdout
        assert paused in _prune("--status", "paused").stdout

    def _completed_in(self, sm: StateManager, directory: Path, pipeline: str) -> str:
        run_id = sm.init_run(pipeline, {}, working_directory=str(directory))
        end(sm, run_id, ExecutionStatus.COMPLETED)
        return run_id

    def test_default_prune_from_elsewhere_keeps_a_run_whose_project_has_its_pipeline(
        self, sm: StateManager, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        kept = self._completed_in(sm, tmp_path, "steps")
        gone = self._completed_in(sm, tmp_path, "gone")
        (tmp_path / "elsewhere").mkdir()
        monkeypatch.chdir(tmp_path / "elsewhere")

        result = _prune("--yes")

        assert "Removed 1 run(s)." in result.stdout
        assert f"{kept}.json" in _files(sm) and f"{gone}.json" not in _files(sm)

    def test_default_prune_from_the_project_keeps_a_run_of_a_removed_worktree(
        self, sm: StateManager, tmp_path: Path
    ) -> None:
        kept = self._completed_in(sm, tmp_path / "removed-worktree", "steps")

        assert kept not in _prune().stdout

    def test_named_live_run_is_refused_with_exit_1(self, sm: StateManager) -> None:
        live = begin_owned(sm, "steps", os.getpid())

        result = _prune(live, "--yes")

        assert result.exit_code == 1
        assert f"sq runs prune: run {live}: run is live; not pruned" in result.stderr
        assert f"{live}.json" in _files(sm)

    @pytest.mark.parametrize(
        "args",
        [
            ("run-x", "--status", "failed"),
            ("--status", "running"),
            ("--older-than", "3 fortnights"),
            ("--older-than", "7"),
        ],
        ids=["run-id-with-status", "not-a-category", "bad-unit", "no-unit"],
    )
    def test_usage_errors_exit_2(self, sm: StateManager, args: tuple[str, ...]) -> None:
        assert _prune(*args).exit_code == 2

    def test_older_than_filters(self, sm: StateManager) -> None:
        failed = begin(sm, "steps")
        end(sm, failed, ExecutionStatus.FAILED)

        assert "No runs to prune." in _prune("--older-than", " 2D ").stdout
        assert failed in _prune("--older-than", "0s").stdout


class TestRunsPruneKind:
    """``sq runs prune --kind`` (slice 484 D8)."""

    @pytest.fixture
    def store(self, sm: StateManager) -> BackgroundReviewStore:
        return BackgroundReviewStore()

    def _records(self, store: BackgroundReviewStore) -> set[str]:
        return {path.stem for path in store.records_dir.glob("*.json")}

    def test_without_kind_a_failed_review_stays(
        self, sm: StateManager, store: BackgroundReviewStore
    ) -> None:
        review_id = make_failed(store)
        run_id = begin(sm, "steps")
        end(sm, run_id, ExecutionStatus.FAILED)

        result = _prune("--yes")

        assert (result.exit_code, result.stderr) == (0, "")
        assert "Removed 1 run(s)." in result.stdout and review_id not in result.stdout
        assert self._records(store) == {review_id}

    def test_kind_review_removes_only_the_failed_one_with_its_log(
        self, sm: StateManager, store: BackgroundReviewStore
    ) -> None:
        completed = make_completed(store, review_record(store, target="1"))
        failed = make_failed(store, review_record(store, target="2"))
        stale = make_stale(store, review_record(store, target="3"))
        run_id = begin(sm, "steps")
        end(sm, run_id, ExecutionStatus.FAILED)

        result = _prune("--kind", "review", "--yes")

        assert result.exit_code == 0, result.output
        assert "Removed 1 review(s)." in result.stdout
        assert self._records(store) == {completed, stale}
        assert not run_log_path(store.records_dir, failed).exists()
        assert run_log_path(store.records_dir, completed).exists()
        assert f"{run_id}.json" in _files(sm)

    def test_ids_are_looked_up_in_both_kinds(
        self, sm: StateManager, store: BackgroundReviewStore
    ) -> None:
        stale = make_stale(store)
        live, _ = make_live(store, review_record(store, target="485"))
        run_id = begin(sm, "steps")
        end(sm, run_id, ExecutionStatus.COMPLETED)

        result = _prune(stale, live, run_id, "--yes")

        assert result.exit_code == 1
        assert f"sq runs prune: review {live}: review is live; not pruned" in result.stderr
        assert "Removed 2 record(s)." in result.stdout
        assert self._records(store) == {live}

    def test_the_preview_names_the_type_and_the_target(
        self, store: BackgroundReviewStore, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("COLUMNS", "200")
        failed = make_failed(store, review_record(store, ReviewType.TASKS, "484"))
        damaged = make_completed(store, review_record(store, target="485"))
        damage(store, damaged)

        result = _prune("--kind", "all")

        rows = {line.split()[0]: line.split()[1:5] for line in result.stdout.splitlines() if line}
        assert rows[failed] == ["review", "tasks", "484", "failed"]
        assert rows[damaged][:3] == ["review", "—", "unreadable"]
        assert "2 review(s) would be removed. Re-run with --yes to delete." in result.stdout
        assert self._records(store) == {failed, damaged}

    def test_an_id_with_kind_is_a_usage_error(self, store: BackgroundReviewStore) -> None:
        run_id = make_failed(store)

        for kind in ("run", "review", "all"):
            assert _prune(run_id, "--kind", kind, "--yes").exit_code == 2
        assert self._records(store) == {run_id}

    @pytest.mark.parametrize(
        ("args", "text"),
        [
            ((), "No runs to prune."),
            (("--kind", "review"), "No reviews to prune."),
            (("--kind", "all"), "No runs or reviews to prune."),
        ],
    )
    def test_nothing_to_prune(self, sm: StateManager, args: tuple[str, ...], text: str) -> None:
        assert text in _prune(*args).stdout


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("30s", timedelta(seconds=30)),
        ("5m", timedelta(minutes=5)),
        (" 2H ", timedelta(hours=2)),
        ("7d", timedelta(days=7)),
        ("1 w", timedelta(weeks=1)),
    ],
)
def test_parse_duration(text: str, expected: timedelta) -> None:
    assert parse_duration(text) == expected


@pytest.mark.parametrize("text", ["", "7", "d", "7y", "-1d", "1.5h"])
def test_parse_duration_rejects(text: str) -> None:
    with pytest.raises(ValueError, match="expected <int><unit>"):
        parse_duration(text)
