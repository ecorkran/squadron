"""``report_usage`` (slice 483 D3, D4): four reports of ``sq stats``, with a limit."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from squadron.mcp_server.tool_spec import DEFAULT_LIMIT, ToolErrorKind
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.pipeline.state import StateManager
from tests.cli.background.support import Scratch
from tests.mcp_server.support import connected_to_squadron
from tests.stats.effort_project import build_project
from tests.stats.producer_support import action, producer_actions, run, step, usage
from tests.stats.repo_support import StatsRepo

_RUN = "run-20261101-p4-00000001"


@pytest.fixture
def runs() -> None:
    """Two runs of slice 176, one of them of ``p5``, and one of slice 2."""
    save_run(_RUN, day=1)
    save_run("run-20261102-p5-00000002", day=2, pipeline="p5")
    save_run("run-20261103-p4-00000003", day=3, slice_index=2)


def save_run(run_id: str, *, day: int, pipeline: str = "p4", slice_index: int = 176) -> None:
    state = run(
        run_id,
        [step("design-0", "design", producer_actions(cost=1.5))],
        pipeline=pipeline,
        slice_index=slice_index,
        started_at=datetime(2026, 11, day, tzinfo=UTC),
    )
    runs_dir = StateManager().runs_dir
    runs_dir.mkdir(parents=True, exist_ok=True)
    (runs_dir / f"{run_id}.json").write_text(state.model_dump_json())


def save_review(project: Path, name: str, date: str | None) -> None:
    directory = project / "project-documents" / "user" / "reviews"
    directory.mkdir(parents=True, exist_ok=True)
    dated = "" if date is None else f"dateCreated: {date}\n"
    (directory / name).write_text(
        f"---\ndocType: review\nverdict: PASS\nreviewType: slice\nslice: one\n{dated}"
        "costUsd: 0.25\ncostBasis: provider\npromptTokens: 10\n---\nBody.\n"
    )


def printed(scratch: Scratch, *arguments: str, cwd: Path | None = None) -> dict[str, Any]:
    done = scratch.run_sq("stats", *arguments, "--json", cwd=cwd)
    assert done.code == 0, done.stderr
    return json.loads(done.stdout)


async def report(name: str, **arguments: object) -> dict[str, Any]:
    async with connected_to_squadron() as caller:
        document = await caller.call(
            "report_usage", decoy_allowed=name == "runs", report=name, **arguments
        )
    assert document["report"] == name
    return document


async def refused(name: str, **arguments: object) -> tuple[str, str]:
    async with connected_to_squadron() as caller:
        return await caller.failure("report_usage", report=name, **arguments)


@pytest.mark.usefixtures("runs")
async def test_a_run_equals_the_command(scratch: Scratch) -> None:
    document = await report("run", run_id=_RUN)
    assert document["usage"] == printed(scratch, "run", _RUN)
    assert document["omitted"] == 0


@pytest.mark.usefixtures("runs")
@pytest.mark.parametrize(
    ("options", "arguments", "count"),
    [
        ([], {}, 4),  # the decoy project's run is one of them
        (["--pipeline", "p5"], {"pipeline": "p5"}, 1),
        (["--slice", "176"], {"slice": 176}, 2),
        (["--slice", "2"], {"slice": "2"}, 1),
    ],
)
async def test_runs_equal_the_command(
    scratch: Scratch, options: list[str], arguments: dict[str, object], count: int
) -> None:
    document = await report("runs", **arguments)
    assert document["usage"] == printed(scratch, "runs", *options)
    assert len(document["usage"]["rows"]) == count


@pytest.mark.parametrize("slice_filter", [None, "one", 175])
async def test_reviews_equal_the_command_apart_from_their_order(
    scratch: Scratch, slice_filter: str | int | None
) -> None:
    save_review(scratch.project, "175-review.slice.one.md", "20261101")
    save_review(scratch.project, "176-review.slice.one.md", "20261102")
    options = [] if slice_filter is None else ["--slice", str(slice_filter)]
    command = printed(scratch, "reviews", *options)
    given = {} if slice_filter is None else {"slice": slice_filter}
    document = await report("reviews", directory=str(scratch.project), **given)
    assert command["rows"]
    command["rows"].reverse()  # the newer review has the later file name
    assert document["usage"] == command


async def test_a_slice_equals_the_command(scratch: Scratch, stats_repo_beside: StatsRepo) -> None:
    root = stats_repo_beside.root
    document = await report("slice", directory=str(root), slice=176)
    assert document["usage"] == printed(scratch, "slice", "176", cwd=root)
    assert document["usage"]["title"] == "Effort Example"
    assert document["omitted"] == 0


@pytest.fixture
def stats_repo_beside(tmp_path: Path) -> StatsRepo:
    """Slice 176 with its plan and history, beside the scratch project."""
    repo = StatsRepo(tmp_path / "effort")
    build_project(repo)
    return repo


async def test_the_newest_reviews_are_kept(tmp_path: Path) -> None:
    dates = {"1-review.a.md": "20261103", "2-review.b.md": None, "3-review.c.md": "20261101"}
    for name, date in dates.items():
        save_review(tmp_path, name, date)
    every = await report("reviews", directory=str(tmp_path))
    one = await report("reviews", directory=str(tmp_path), limit=1)
    names = [row["file"] for row in every["usage"]["rows"]]
    assert names == ["1-review.a.md", "3-review.c.md", "2-review.b.md"]
    assert [row["file"] for row in one["usage"]["rows"]] == names[:1]
    assert (every["omitted"], one["omitted"]) == (0, 2)
    assert one["usage"]["totals"] == every["usage"]["totals"]
    assert one["usage"]["totals"]["cost_usd"] == 0.75


async def test_the_last_actions_and_the_newest_runs_are_kept() -> None:
    actions = [
        action("dispatch", usage_record=usage(cost=float(number)))
        for number in range(DEFAULT_LIMIT + 5)
    ]
    state = run(_RUN, [step("work", "phase", actions)])
    (StateManager().runs_dir / f"{_RUN}.json").write_text(state.model_dump_json())
    save_run("run-20261103-p4-00000003", day=3)

    of_run = await report("run", run_id=_RUN)
    costs = [row["usage"]["cost_usd"] for row in of_run["usage"]["rows"]]
    assert costs == [float(number) for number in range(5, DEFAULT_LIMIT + 5)]
    assert of_run["omitted"] == 5
    assert of_run["usage"]["totals"]["priced"] == DEFAULT_LIMIT + 5

    of_runs = await report("runs", pipeline="p4", limit=1)
    (row,) = of_runs["usage"]["rows"]
    every = await report("runs", pipeline="p4")
    assert row == every["usage"]["rows"][0]
    assert of_runs["omitted"] == 1
    assert of_runs["usage"]["totals"] == every["usage"]["totals"]


@pytest.mark.parametrize(
    ("name", "arguments", "named"),
    [
        ("run", {}, "run_id: "),
        ("run", {"run_id": _RUN, "slice": 1}, "slice: "),
        ("run", {"run_id": "../x"}, "run_id: "),
        ("runs", {"slice": "one"}, "slice: "),
        ("runs", {"directory": "/"}, "directory: "),
        ("reviews", {}, "directory: "),
        ("slice", {"directory": "/"}, "slice: "),
        ("slice", {"directory": "/", "slice": 1, "limit": 5}, "limit: "),
        ("everything", {}, "report: "),
    ],
)
async def test_arguments_that_do_not_fit_the_report(
    name: str, arguments: dict[str, object], named: str
) -> None:
    kind, message = await refused(name, **arguments)
    assert kind == ToolErrorKind.INVALID_ARGUMENTS
    assert named in message


@pytest.mark.usefixtures("runs")
async def test_a_run_that_cannot_be_read() -> None:
    assert (await refused("run", run_id="run-none"))[0] == StartFailureKind.RUN_NOT_FOUND
    (StateManager().runs_dir / f"{_RUN}.json").write_text("{")
    assert (await refused("run", run_id=_RUN))[0] == StartFailureKind.RUN_UNREADABLE


async def test_a_slice_that_cannot_be_reported(stats_repo_beside: StatsRepo, tmp_path: Path) -> None:
    unknown = await refused("slice", directory=str(stats_repo_beside.root), slice=999)
    outside = tmp_path / "outside"
    outside.mkdir()
    no_repository = await refused("slice", directory=str(outside), slice=176)
    assert unknown[0] == no_repository[0] == ToolErrorKind.REPORT_FAILED
    assert "slice 999 is in no slice plan" in unknown[1]
    assert str(outside) in no_repository[1]
