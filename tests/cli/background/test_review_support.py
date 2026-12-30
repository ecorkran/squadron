"""The support for reviews in real processes: foreground reviews against it (slice 484)."""

from __future__ import annotations

import pytest

from tests.cli.background.code_host import NUMBER, Behavior, Call, CodeHost, SshMode
from tests.cli.background.review_project import (
    FAILING,
    GATED_SLICE,
    INITIATIVE,
    RECIPE,
    SLICE,
    SPLIT_SLICE,
    saved_reviews,
)
from tests.cli.background.support import ALIAS, OTHER_ALIAS, HttpError, Scratch


@pytest.mark.parametrize(
    ("arguments", "saved"),
    [
        (("slice", str(SLICE)), [f"{SLICE}-review.slice.example.md"]),
        (("tasks", str(SLICE)), [f"{SLICE}-review.tasks.example.md"]),
        (("arch", str(INITIATIVE)), [f"{INITIATIVE}-review.arch.example.md"]),
        (("code", str(SLICE)), [f"{SLICE}-review.code.example.md"]),
    ],
)
def test_a_review_of_the_project(
    review_scratch: Scratch, arguments: tuple[str, ...], saved: list[str]
) -> None:
    result = review_scratch.run_sq("review", *arguments, "--model", ALIAS)
    assert result.code == 0, result.stdout + result.stderr
    assert saved_reviews(review_scratch.project) == saved
    assert review_scratch.model.requests == 1
    assert not review_scratch.reviews.records_dir.exists()


def test_a_review_of_a_pull_request(review_scratch: Scratch, code_host: CodeHost) -> None:
    result = review_scratch.run_sq("review", "pr", str(NUMBER), "--model", ALIAS, "--post")
    assert result.code == 0, result.stdout + result.stderr
    assert saved_reviews(review_scratch.project) == [f"pr-{NUMBER}-review.code.md"]
    assert review_scratch.model.requests == 1
    assert "return 2" in review_scratch.model.prompts[0]
    (written,) = code_host.writes()
    assert written.call is Call.POST
    assert not review_scratch.reviews.records_dir.exists()


def test_the_other_task_files(review_scratch: Scratch) -> None:
    result = review_scratch.run_sq("review", "tasks", str(GATED_SLICE), "--model", ALIAS)
    assert (result.code, review_scratch.model.requests) == (2, 0), result.stdout + result.stderr
    result = review_scratch.run_sq("review", "tasks", str(SPLIT_SLICE), "--model", ALIAS)
    assert (result.code, review_scratch.model.requests) == (0, 2), result.stdout + result.stderr
    assert len(saved_reviews(review_scratch.project)) == 3


def test_the_model_answers_by_the_request(review_scratch: Scratch) -> None:
    model = review_scratch.model
    model.reply = lambda asked: FAILING if asked.model == "other-model" else "no review at all"
    result = review_scratch.run_sq("review", "code", str(SLICE), "--model", RECIPE)
    assert result.code == 2, result.stdout + result.stderr
    # A reviewer that gives no verdict is asked once more.
    assert sorted(model.asked) == ["other-model", "stub-model", "stub-model"]
    result = review_scratch.run_sq("review", "slice", str(SLICE), "--model", OTHER_ALIAS)
    assert result.code == 2, result.stdout + result.stderr
    model.reply = lambda _: HttpError()
    result = review_scratch.run_sq("review", "slice", str(SLICE), "--model", ALIAS)
    assert result.code not in (0, 2), result.stdout + result.stderr


@pytest.mark.parametrize("behavior", [b for b in Behavior if b not in (Behavior.ANSWER, Behavior.HANG)])
def test_a_host_that_does_not_answer(
    review_scratch: Scratch, code_host: CodeHost, behavior: Behavior
) -> None:
    code_host.set(Call.RESOLVE, behavior)
    result = review_scratch.run_sq("review", "pr", str(NUMBER), "--model", ALIAS)
    assert (result.code, review_scratch.model.requests) == (1, 0), result.stdout + result.stderr
    assert [made.call for made in code_host.calls()] == [Call.RESOLVE]


def test_a_fetch_that_fails(review_scratch: Scratch, code_host: CodeHost) -> None:
    code_host.set_ssh(SshMode.FAIL)
    result = review_scratch.run_sq("review", "pr", str(NUMBER), "--model", ALIAS)
    assert (result.code, review_scratch.model.requests) == (1, 0), result.stdout + result.stderr
    code_host.wait_for_fetch()
