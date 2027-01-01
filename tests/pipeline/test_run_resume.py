"""Which pipeline a run belongs to, where it resumes and how (slice 481)."""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.pipeline.batch_report import BatchReport
from squadron.pipeline.control_params import RUN_PRODUCER_ONLY, RUN_UNTIL
from squadron.pipeline.loader import project_pipelines_dir
from squadron.pipeline.run_liveness import RunLiveness
from squadron.pipeline.run_resume import (
    DefinitionCache,
    ResumeKind,
    ResumePoint,
    ResumeProblem,
    RunDirectoryUnknownError,
    load_run_definition,
    resolve_resume,
    run_definition_loader,
)
from squadron.pipeline.state import RunState, StateManager
from tests.pipeline.run_listing_support import (
    STEP_NAMES,
    Counting,
    fail_at,
    write_batch_pipeline,
    write_step_pipeline,
)


@pytest.fixture
def sm(tmp_path: Path) -> StateManager:
    return StateManager(runs_dir=tmp_path / "runs")


@pytest.fixture
def elsewhere(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """An empty directory the process is in, and an empty HOME."""
    directory = tmp_path / "elsewhere"
    directory.mkdir()
    monkeypatch.chdir(directory)
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    return directory


def _run_in(sm: StateManager, directory: Path | None, pipeline: str = "steps") -> RunState:
    recorded = None if directory is None else str(directory)
    return sm.load(sm.init_run(pipeline, {}, working_directory=recorded))


def _step_project(directory: Path) -> Path:
    write_step_pipeline(project_pipelines_dir(directory), "steps")
    return directory


class TestLoadRunDefinition:
    def test_each_run_gets_the_pipeline_of_its_own_project(
        self, sm: StateManager, tmp_path: Path, elsewhere: Path
    ) -> None:
        one, two = _step_project(tmp_path / "one"), tmp_path / "two"
        write_batch_pipeline(project_pipelines_dir(two), "steps")

        first = load_run_definition(_run_in(sm, one), elsewhere)
        second = load_run_definition(_run_in(sm, two), elsewhere)

        assert [step.name for step in first.steps] == STEP_NAMES
        assert [step.step_type for step in second.steps] == ["each"]

    def test_a_file_of_that_name_in_the_runs_directory_comes_first(
        self, sm: StateManager, tmp_path: Path, elsewhere: Path
    ) -> None:
        project = _step_project(tmp_path / "one")
        write_batch_pipeline(project, "steps")
        (project / "steps.yaml").rename(project / "steps")

        definition = load_run_definition(_run_in(sm, project), None)

        assert [step.step_type for step in definition.steps] == ["each"]

    def test_no_directory_at_all_is_an_error_naming_the_run(
        self, sm: StateManager, elsewhere: Path
    ) -> None:
        _step_project(elsewhere)  # the current directory has it; that must not matter
        state = _run_in(sm, None)

        with pytest.raises(RunDirectoryUnknownError, match=state.run_id):
            load_run_definition(state, None)

    def test_a_run_without_a_directory_uses_the_one_given(
        self, sm: StateManager, tmp_path: Path, elsewhere: Path
    ) -> None:
        project = _step_project(tmp_path / "one")

        assert load_run_definition(_run_in(sm, None), project).name == "steps"

    def test_a_recorded_pipeline_path_needs_no_directory(
        self, sm: StateManager, tmp_path: Path, elsewhere: Path
    ) -> None:
        write_step_pipeline(tmp_path / "files", "steps")
        path = str(tmp_path / "files" / "steps.yaml")
        state = sm.load(sm.init_run("steps", {}, pipeline_path=path))

        assert load_run_definition(state, None).name == "steps"

    def test_a_directory_that_is_gone_gives_way_to_the_one_given(
        self, sm: StateManager, tmp_path: Path, elsewhere: Path
    ) -> None:
        project = _step_project(tmp_path / "one")

        assert load_run_definition(_run_in(sm, tmp_path / "gone"), project).name == "steps"

    def test_a_directory_that_is_gone_with_none_given_still_finds_a_built_in(
        self, sm: StateManager, tmp_path: Path, elsewhere: Path
    ) -> None:
        _step_project(elsewhere)
        gone = tmp_path / "gone"

        assert load_run_definition(_run_in(sm, gone, "p4"), None).name == "p4"
        with pytest.raises(FileNotFoundError):
            load_run_definition(_run_in(sm, gone), None)


class TestDefinitionCache:
    def test_one_name_in_two_directories_is_two_pipelines_and_one_failure(
        self, sm: StateManager, tmp_path: Path, elsewhere: Path
    ) -> None:
        project = _step_project(tmp_path / "one")
        for name in ("two", "three"):
            (tmp_path / name).mkdir()
        loader = Counting(run_definition_loader(None))
        cache = DefinitionCache(loader)
        found = _run_in(sm, project)

        assert cache.get(found) is cache.get(found)
        assert [cache.get(_run_in(sm, tmp_path / name)) for name in ("two", "three")] == [None, None]
        assert len(loader.calls) == 3
        assert list(cache.failures) == ["steps"]

    def test_undecodable_text_is_a_pipeline_that_does_not_load(
        self, sm: StateManager, tmp_path: Path, elsewhere: Path
    ) -> None:
        project = _step_project(tmp_path / "one")
        (project_pipelines_dir(project) / "steps.yaml").write_bytes(b"description: \xff\n")

        assert DefinitionCache(run_definition_loader(None)).get(_run_in(sm, project)) is None

    def test_an_unknown_directory_passes_through(self, sm: StateManager, elsewhere: Path) -> None:
        with pytest.raises(RunDirectoryUnknownError):
            DefinitionCache(run_definition_loader(None)).get(_run_in(sm, None))


_PRODUCER_SECOND = "steps:\n  - devlog: { mode: auto }\n  - design: { phase: 4 }\n"


class TestRunsCutShortOnPurpose:
    """--producer-only and --until runs resume on the steps they have (D8)."""

    def _failed(
        self, sm: StateManager, project: Path, params: dict[str, object], step: str, *done: str
    ) -> RunState:
        run_id = sm.init_run("steps", params, working_directory=str(project))
        fail_at(sm, run_id, step, done=list(done))
        return sm.load(run_id)

    def _resolve(
        self, sm: StateManager, state: RunState
    ) -> tuple[ResumePoint | None, ResumeProblem | None]:
        cache = DefinitionCache(run_definition_loader(None))
        return resolve_resume(state, sm.runs_dir, cache, BatchReport.load, None)

    def test_a_producer_only_run_resumes_at_its_producer(
        self, sm: StateManager, tmp_path: Path, elsewhere: Path
    ) -> None:
        pipelines = project_pipelines_dir(tmp_path)
        pipelines.mkdir(parents=True)
        (pipelines / "steps.yaml").write_text(_PRODUCER_SECOND)
        state = self._failed(sm, tmp_path, {RUN_PRODUCER_ONLY: True}, "design-1")

        assert self._resolve(sm, state) == (ResumePoint(ResumeKind.STEP, "design-1"), None)

    def test_an_until_run_never_resumes_past_its_step(
        self, sm: StateManager, tmp_path: Path, elsewhere: Path
    ) -> None:
        project = _step_project(tmp_path / "one")
        params: dict[str, object] = {RUN_UNTIL: STEP_NAMES[1]}
        failed = self._failed(sm, project, params, STEP_NAMES[1], STEP_NAMES[0])
        # Failed after its last step was saved: STEP_NAMES[2] is not a step of this run.
        finished = failed.model_copy(deep=True)
        finished.completed_steps[-1].status = "completed"

        assert self._resolve(sm, failed) == (ResumePoint(ResumeKind.STEP, STEP_NAMES[1]), None)
        assert self._resolve(sm, finished) == (None, ResumeProblem.NO_UNFINISHED_STEP)

    def test_an_until_run_whose_step_left_the_file_has_no_resume_point(
        self, sm: StateManager, tmp_path: Path, elsewhere: Path
    ) -> None:
        project = _step_project(tmp_path / "one")
        state = self._failed(sm, project, {RUN_UNTIL: "removed"}, STEP_NAMES[0])

        assert self._resolve(sm, state) == (None, ResumeProblem.PIPELINE_CHANGED)

    def test_a_producer_only_run_whose_file_has_an_unknown_step_type_has_no_resume_point(
        self, sm: StateManager, tmp_path: Path, elsewhere: Path
    ) -> None:
        pipelines = project_pipelines_dir(tmp_path)
        pipelines.mkdir(parents=True)
        (pipelines / "steps.yaml").write_text(_PRODUCER_SECOND.replace("devlog", "devlgo"))
        state = self._failed(sm, tmp_path, {RUN_PRODUCER_ONLY: True}, "design-1")

        assert self._resolve(sm, state) == (None, ResumeProblem.PIPELINE_CHANGED)


@pytest.mark.parametrize("liveness", list(RunLiveness))
def test_only_an_orphaned_running_run_has_a_resume_point(
    sm: StateManager, tmp_path: Path, elsewhere: Path, liveness: RunLiveness
) -> None:
    state = _run_in(sm, _step_project(tmp_path / "one"))
    loader = Counting(run_definition_loader(None))

    found = resolve_resume(state, sm.runs_dir, DefinitionCache(loader), BatchReport.load, liveness)

    orphaned = liveness is RunLiveness.ORPHANED
    assert found == (ResumePoint(ResumeKind.STEP, STEP_NAMES[0]) if orphaned else None, None)
    assert len(loader.calls) == int(orphaned)
