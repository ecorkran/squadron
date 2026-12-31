"""``sq review pr --post --from FILE`` and ``--drop``: post a saved review (387 D14)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner, Result

from squadron.cli.app import app
from squadron.cli.commands.review_pr import PrTarget
from squadron.cli.commands.review_pr_from import REVIEW_RUN_OPTIONS, drop_ids
from squadron.codehost.models import PullRequestRecord
from squadron.review.models import ReviewFinding, ReviewResult, Severity, Verdict
from squadron.review.persistence import save_review_result
from squadron.review.pr_comment import PASS_FOR_ANOTHER_AUTHOR
from squadron.review.pr_unthreaded import UNTHREADED_MARKER_PREFIX
from squadron.review.rules import RulesSource
from tests.cli.pr_inline_support import (
    arm_from,
    finding,
    posted_summary,
    read_script,
    review_calls,
    review_payload_of,
    review_write,
    summary_calls,
    summary_update,
    summary_write,
)
from tests.cli.pr_post_support import (
    HEAD_SHA,
    PARITY_BASE,
    RECORD,
    arm,
    runner_of,
    stub_review_result,
)

OTHER_SHA = "c" * 40
TARGET_ARGS = ["review", "pr", "83"]


@pytest.fixture(autouse=True)
def _hermetic_pr_repo(pr_review_repo: Path) -> None:
    """Range resolution is real git; never read the surrounding checkout's refs."""


def _verdict(findings: tuple[ReviewFinding, ...]) -> Verdict:
    severities = {f.severity for f in findings}
    if Severity.FAIL in severities:
        return Verdict.FAIL
    return Verdict.CONCERNS if Severity.CONCERN in severities else Verdict.PASS


def _result(*findings: ReviewFinding) -> ReviewResult:
    return stub_review_result(verdict=_verdict(findings), findings=list(findings))


def save(tmp_path: Path, *findings: ReviewFinding, record: PullRequestRecord = RECORD) -> Path:
    """A saved review, written by the saver with a PR target, as ``--json`` writes it."""
    target = PrTarget(record, RulesSource.PROJECT, qualify=False)
    return save_review_result(
        _result(*findings),
        "code",
        as_json=True,
        reviews_dir=tmp_path / "saved",
        target=target,
        json_fields=target.json_fields(),
    )


def from_args(path: Path, *extra: str) -> list[str]:
    return [*TARGET_ARGS, "--post", "--from", str(path), *extra]


def write_stdins(patched_host: dict[str, object]) -> list[str | None]:
    return [call.stdin for call in runner_of(patched_host).write_calls()]


def thread_bodies(patched_host: dict[str, object]) -> list[str]:
    return [t["body"] for t in review_payload_of(patched_host)["comments"]]


@pytest.fixture
def review_calls_made(monkeypatch: pytest.MonkeyPatch) -> list[object]:
    """Counts the review runs; each one saves its result as ``--json`` would."""
    made: list[object] = []

    def _fake(*_args: object, **kwargs: object) -> ReviewResult:
        result = _result(
            finding("a fail", "src/a.py:1", Severity.FAIL),
            finding("elsewhere", "src/other.py:5"),
        )
        made.append(result)
        kwargs["persist"].run(result)  # type: ignore[attr-defined]
        return result

    monkeypatch.setattr("squadron.cli.commands.review_pr._run_review_command", _fake)
    return made


def test_posting_a_saved_review_sends_what_the_direct_post_sent(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    review_calls_made: list[object],
    tmp_path: Path,
) -> None:
    out = tmp_path / "saved"
    arm(patched_host, *read_script(), *summary_write(), *review_write(), *summary_update())
    direct = cli_runner.invoke(
        app,
        [*TARGET_ARGS, "--no-tools", "--json", "--reviews-dir", str(out), "--post", "--inline"],
    )
    # The fail finding is the exit code's business; the post is what is compared.
    assert direct.exit_code in (0, 1, 2), direct.output
    direct_stdins = write_stdins(patched_host)
    assert len(direct_stdins) == 3
    (saved,) = out.glob("pr-83-review.code*.json")
    before = saved.read_bytes()

    arm_from(patched_host, *summary_write(), *review_write(), *summary_update())
    posted = cli_runner.invoke(app, from_args(saved, "--inline"))

    assert posted.exit_code == 0, posted.output
    assert write_stdins(patched_host) == direct_stdins
    assert len(review_calls_made) == 1, "--from ran a review"
    assert saved.read_bytes() == before
    assert [p.name for p in out.iterdir()] == [saved.name], "--from saved something"


def test_dropping_two_findings_leaves_them_out_everywhere(
    cli_runner: CliRunner, patched_host: dict[str, object], tmp_path: Path
) -> None:
    saved = save(
        tmp_path,
        finding("kept fail", "src/a.py:1", Severity.FAIL),
        finding("dropped on line", "src/a.py:1"),
        finding("dropped outside", "src/other.py:5"),
        finding("kept note", "src/a.py:1", Severity.NOTE),
    )
    ids = {f["summary"]: f["id"] for f in json.loads(saved.read_text())["structured_findings"]}
    drop = f"{ids['dropped on line']},{ids['dropped outside']}"
    arm_from(patched_host, *summary_write(), *review_write(), *summary_update())

    result = cli_runner.invoke(app, from_args(saved, "--inline", "--drop", drop))

    assert result.exit_code == 0, result.output
    summary = posted_summary(patched_host)
    assert "_Posted 2 of 4 findings._" in summary
    assert "## Squadron review — FAIL" in summary
    assert "dropped" not in summary
    assert UNTHREADED_MARKER_PREFIX not in summary
    (body,) = thread_bodies(patched_host)
    assert "kept fail" in body
    assert "dropped" not in json.dumps(review_payload_of(patched_host))


def test_dropping_every_concern_and_fail_posts_a_pass_and_no_review(
    cli_runner: CliRunner, patched_host: dict[str, object], tmp_path: Path
) -> None:
    saved = save(
        tmp_path,
        finding("a fail", "src/a.py:1", Severity.FAIL),
        finding("a concern", "src/a.py:1"),
        finding("a note", "src/a.py:1", Severity.NOTE),
    )
    ids = [f["id"] for f in json.loads(saved.read_text())["structured_findings"]]
    arm_from(patched_host, *summary_write())

    result = cli_runner.invoke(app, from_args(saved, "--inline", "--drop", ids[0], "--drop", ids[1]))

    assert result.exit_code == 0, result.output
    assert review_calls(patched_host) == []
    summary = posted_summary(patched_host)
    assert f"## Squadron review — {PASS_FOR_ANOTHER_AUTHOR}" in summary
    assert "_Posted 1 of 3 findings._" in summary


def test_dropping_every_finding_says_no_findings_and_keeps_the_count(
    cli_runner: CliRunner, patched_host: dict[str, object], tmp_path: Path
) -> None:
    saved = save(tmp_path, finding("a concern", "src/a.py:1"))
    (found,) = json.loads(saved.read_text())["structured_findings"]
    arm_from(patched_host, *summary_write())

    result = cli_runner.invoke(app, from_args(saved, "--drop", found["id"]))

    assert result.exit_code == 0, result.output
    summary = posted_summary(patched_host)
    assert "_No findings._" in summary
    assert "_Posted 0 of 1 findings._" in summary


def test_a_saved_fail_posts_and_exits_zero(
    cli_runner: CliRunner, patched_host: dict[str, object], tmp_path: Path
) -> None:
    saved = save(tmp_path, finding("a fail", "src/a.py:1", Severity.FAIL))
    arm_from(patched_host, *summary_write())

    result = cli_runner.invoke(app, from_args(saved))

    assert result.exit_code == 0, result.output
    assert "## Squadron review — FAIL" in posted_summary(patched_host)


# --- D14's refusal table ---------------------------------------------------------------


def _assert_refused_before_any_call(
    result: Result, patched_host: dict[str, object], needle: str
) -> None:
    assert result.exit_code == 1, result.output
    assert needle in " ".join(result.output.split()), result.output
    assert patched_host["runner"] is None, "the host was built, so a call could have been made"


def test_from_without_post_is_refused(
    cli_runner: CliRunner, patched_host: dict[str, object], tmp_path: Path
) -> None:
    saved = save(tmp_path, finding("x", "src/a.py:1"))
    arm_from(patched_host)
    result = cli_runner.invoke(app, [*TARGET_ARGS, "--from", str(saved)])
    _assert_refused_before_any_call(result, patched_host, "--from requires --post")


def test_drop_without_from_is_refused(cli_runner: CliRunner, patched_host: dict[str, object]) -> None:
    arm(patched_host)
    result = cli_runner.invoke(app, [*PARITY_BASE, "--post", "--drop", "F001"])
    _assert_refused_before_any_call(result, patched_host, "--drop requires --from")


_OPTION_VALUES = {
    "--model": ["opus"],
    "--effort": ["low"],
    "--profile": ["sdk"],
    "--rules": ["rules.md"],
    "--rules-dir": ["rules"],
    "--no-rules": [],
    "--no-tools": [],
    "--output": ["terminal"],
    "--output-path": ["out.json"],
    "--reviews-dir": ["reviews"],
    "--json": [],
    "--no-save": [],
}


def test_every_refused_option_is_in_the_table_once() -> None:
    assert [flag for _, flag in REVIEW_RUN_OPTIONS] == list(_OPTION_VALUES)
    assert len(REVIEW_RUN_OPTIONS) == 12


@pytest.mark.parametrize("flag", list(_OPTION_VALUES), ids=list(_OPTION_VALUES))
def test_a_review_shaping_option_with_from_is_refused_naming_it(
    cli_runner: CliRunner, patched_host: dict[str, object], tmp_path: Path, flag: str
) -> None:
    saved = save(tmp_path, finding("x", "src/a.py:1"))
    arm_from(patched_host)
    result = cli_runner.invoke(app, from_args(saved, flag, *_OPTION_VALUES[flag]))
    _assert_refused_before_any_call(result, patched_host, f"{flag} cannot be used with --from")


@pytest.mark.parametrize(
    ("content", "needle"),
    [
        (None, "cannot read"),
        ("{not json", "is not JSON"),
        (json.dumps({"verdict": "PASS", "structured_findings": []}), "pr, reviewed_sha"),
    ],
    ids=["missing", "not-json", "no-pr-no-sha"],
)
def test_a_file_that_is_not_a_saved_review_makes_no_call(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    tmp_path: Path,
    content: str | None,
    needle: str,
) -> None:
    path = tmp_path / "review.json"
    if content is not None:
        path.write_text(content)
    arm_from(patched_host)
    result = cli_runner.invoke(app, from_args(path))
    _assert_refused_before_any_call(result, patched_host, needle)
    assert "sq review pr --json" in " ".join(result.output.split()) or content is None


def test_an_unknown_drop_id_is_named_and_nothing_is_called(
    cli_runner: CliRunner, patched_host: dict[str, object], tmp_path: Path
) -> None:
    saved = save(tmp_path, finding("x", "src/a.py:1"))
    arm_from(patched_host)
    result = cli_runner.invoke(app, from_args(saved, "--drop", "F099"))
    _assert_refused_before_any_call(result, patched_host, "F099")


def test_a_file_for_another_pull_request_names_both_keys_and_writes_nothing(
    cli_runner: CliRunner, patched_host: dict[str, object], tmp_path: Path
) -> None:
    from dataclasses import replace

    saved = save(tmp_path, finding("x", "src/a.py:1"), record=replace(RECORD, number=7))
    arm_from(patched_host)
    result = cli_runner.invoke(app, from_args(saved))

    assert result.exit_code == 1, result.output
    flat = " ".join(result.output.split())
    assert "github.com/ecorkran/squadron#7" in flat and "github.com/ecorkran/squadron#83" in flat
    assert runner_of(patched_host).write_calls() == []


def test_inline_after_a_push_names_both_shas_and_writes_nothing(
    cli_runner: CliRunner, patched_host: dict[str, object], tmp_path: Path
) -> None:
    from dataclasses import replace

    saved = save(tmp_path, finding("x", "src/a.py:1"), record=replace(RECORD, head_sha=OTHER_SHA))
    arm_from(patched_host)
    result = cli_runner.invoke(app, from_args(saved, "--inline"))

    assert result.exit_code == 1, result.output
    flat = " ".join(result.output.split())
    assert OTHER_SHA in flat and HEAD_SHA in flat
    assert "without --inline" in flat
    assert runner_of(patched_host).write_calls() == []


def test_the_same_push_without_inline_posts_with_the_staleness_line(
    cli_runner: CliRunner, patched_host: dict[str, object], tmp_path: Path
) -> None:
    from dataclasses import replace

    saved = save(tmp_path, finding("x", "src/a.py:1"), record=replace(RECORD, head_sha=OTHER_SHA))
    arm_from(patched_host, *summary_write())
    result = cli_runner.invoke(app, from_args(saved))

    assert result.exit_code == 0, result.output
    assert f"reviewed `{OTHER_SHA[:7]}`, the pull request is now at `{HEAD_SHA[:7]}`" in (
        posted_summary(patched_host)
    )
    assert len(summary_calls(patched_host)) == 1


def test_drop_ids_split_strip_and_skip_empties() -> None:
    assert drop_ids(["F001, F002", "F003,", " "]) == ["F001", "F002", "F003"]
    assert drop_ids(None) == []
