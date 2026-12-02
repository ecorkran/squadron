"""Tests for the trailer that names a pipeline commit's writer models."""

from __future__ import annotations

from squadron.core.models import Effort
from squadron.pipeline.models import DISPATCH_MODEL_KEY, ActionResult
from squadron.pipeline.usage_capture import stamp_effort_sent
from squadron.pipeline.writer_trailer import with_writer_trailers, writer_models

SONNET = "claude-sonnet-5-5"
OPUS = "claude-opus-5-5"


def _dispatch(model: str | None, *, success: bool = True) -> ActionResult:
    metadata: dict[str, object] = {} if model is None else {DISPATCH_MODEL_KEY: model}
    return ActionResult(success=success, action_type="dispatch", outputs={}, metadata=metadata)


def _commit(*, committed: bool) -> ActionResult:
    return ActionResult(success=True, action_type="commit", outputs={"committed": committed})


def _review(model: str) -> ActionResult:
    return ActionResult(
        success=True, action_type="review", outputs={}, metadata={DISPATCH_MODEL_KEY: model}
    )


def test_a_dispatch_before_the_commit_names_its_model() -> None:
    assert writer_models({"dispatch-0": _dispatch(SONNET)}) == (SONNET,)


def test_dispatches_before_the_last_commit_are_left_out() -> None:
    prior = {
        "design:dispatch-0": _dispatch(OPUS),
        "design:commit-1": _commit(committed=True),
        "dispatch-0": _dispatch(SONNET),
    }

    assert writer_models(prior) == (SONNET,)


def test_a_commit_that_had_nothing_to_commit_does_not_end_the_search() -> None:
    prior = {
        "a:dispatch-0": _dispatch(OPUS),
        "a:commit-1": _commit(committed=False),
        "dispatch-0": _dispatch(SONNET),
    }

    assert writer_models(prior) == (OPUS, SONNET)


def test_models_are_listed_once_in_dispatch_order() -> None:
    prior = {
        "a": _dispatch(SONNET),
        "b": _dispatch(OPUS),
        "c": _dispatch(SONNET),
    }

    assert writer_models(prior) == (SONNET, OPUS)


def test_a_failed_dispatch_still_counts() -> None:
    assert writer_models({"a": _dispatch(SONNET, success=False)}) == (SONNET,)


def test_a_reviewer_is_not_a_writer() -> None:
    assert writer_models({"a": _dispatch(SONNET), "b": _review(OPUS)}) == (SONNET,)


def _dispatch_at(model: str, effort: Effort | None) -> ActionResult:
    result = _dispatch(model)
    stamp_effort_sent(result.metadata, effort)
    return result


def test_the_effort_a_dispatch_sent_follows_its_model() -> None:
    assert writer_models({"a": _dispatch_at(SONNET, Effort.high)}) == (f"{SONNET} (high)",)


def test_a_dispatch_that_sent_no_effort_names_the_model_alone() -> None:
    assert writer_models({"a": _dispatch_at(SONNET, None)}) == (SONNET,)


def test_one_model_at_two_efforts_is_two_writers() -> None:
    prior = {"a": _dispatch_at(SONNET, Effort.high), "b": _dispatch_at(SONNET, Effort.xhigh)}

    assert writer_models(prior) == (f"{SONNET} (high)", f"{SONNET} (xhigh)")


def test_no_dispatch_and_a_dispatch_with_no_model_name_nobody() -> None:
    assert writer_models({}) == ()
    assert writer_models({"a": _dispatch(None)}) == ()


def test_trailers_are_the_last_paragraph_one_line_per_writer() -> None:
    message = with_writer_trailers("fix: stop the leak\n\nFixes #12", (SONNET, OPUS))

    assert message == (
        f"fix: stop the leak\n\nFixes #12\n\nCo-Authored-By: {SONNET}\nCo-Authored-By: {OPUS}"
    )


def test_no_writer_leaves_the_message_alone() -> None:
    assert with_writer_trailers("docs: add DEVLOG entry", ()) == "docs: add DEVLOG entry"
