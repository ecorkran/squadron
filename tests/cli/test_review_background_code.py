"""``sq review code --background`` (slice 484)."""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.recipes.recipe_search import PROJECT_RECIPES_DIR
from squadron.review.persistence import REVIEWS_DIR
from tests.cli.background.review_project import (
    PLANNED_SLICE,
    RECIPE,
    RULES_FILE,
    SLICE,
    SLICE_BRANCH,
    failure_of,
    refused_review,
    saved_reviews,
    start_review,
    unnamed_file,
    without_times,
)
from tests.cli.background.support import ALIAS, OTHER_ALIAS, Scratch
from tests.conftest import run_test_git

FILES = ("--files", "src/*.py")
KEYED_ALIAS = "keyed"


def _refused(scratch: Scratch, *arguments: str, model: str = ALIAS) -> tuple[str, str]:
    """The kind and the message of a code review that must not start."""
    failure = failure_of(refused_review(scratch, "code", *arguments, model=model))
    return str(failure["kind"]), str(failure["message"])


def test_the_code_of_a_slice(review_scratch: Scratch) -> None:
    file = review_scratch.project / REVIEWS_DIR / f"{SLICE}-review.code.example.md"
    assert review_scratch.run_sq("review", "code", str(SLICE), "--model", ALIAS).code == 0
    in_the_foreground = without_times(file)
    file.unlink()
    receipt = start_review(review_scratch, "code", str(SLICE))
    assert receipt["review"] == {"type": "code", "target": str(SLICE)}
    record = review_scratch.wait_for_review(receipt)
    assert (record.status, record.named, record.model) == ("completed", True, ALIAS)
    assert [saved.path for saved in record.reviews] == [str(file)]
    assert without_times(file) == in_the_foreground


def test_two_reviews_of_one_diff(review_scratch: Scratch) -> None:
    run_test_git(review_scratch.project, "checkout", "-q", SLICE_BRANCH)
    review_scratch.model.hold()
    receipts = [start_review(review_scratch, "code", "--diff", "main") for _ in range(2)]
    assert [receipt["review"] for receipt in receipts] == [{"type": "code", "target": "main"}] * 2
    review_scratch.model.wait_for_request(2)
    review_scratch.model.release()
    for receipt in receipts:
        record = review_scratch.wait_for_review(receipt)
        assert (record.status, record.named) == ("completed", False)
        assert [saved.path for saved in record.reviews] == [str(unnamed_file(receipt))]
        assert review_scratch.run_sq("runs", "prune", record.run_id, "--yes").code == 0
    assert review_scratch.reviews.scan().reviews == []
    assert all(unnamed_file(receipt).is_file() for receipt in receipts)
    assert saved_reviews(review_scratch.project) == []


def test_a_recipe_reviews_the_code(review_scratch: Scratch) -> None:
    receipt = start_review(review_scratch, "code", str(SLICE), model=RECIPE)
    record = review_scratch.wait_for_review(receipt)
    assert (record.status, record.model) == ("completed", RECIPE)
    assert len(record.reviews) == 1
    assert len(set(review_scratch.model.asked)) == 2


@pytest.mark.parametrize(
    ("arguments", "kind"),
    [
        (["--diff", "HEAD"], "nothing_to_review"),
        (["--diff", "nosuch"], "invalid_parameter"),
        (["--diff", "nosuch..HEAD"], "invalid_parameter"),
        (["--commit", "nosuch"], "invalid_parameter"),
        ([str(PLANNED_SLICE)], "nothing_to_review"),
        ([], "missing_parameter"),
        (["x12"], "invalid_parameter"),
    ],
)
def test_nothing_that_can_be_reviewed(review_scratch: Scratch, arguments: list[str], kind: str) -> None:
    assert _refused(review_scratch, *arguments)[0] == kind


def test_a_review_without_git(review_scratch: Scratch, monkeypatch: pytest.MonkeyPatch) -> None:
    with monkeypatch.context() as during:  # PATH must be back for the clean-up
        during.setenv("PATH", "/nowhere")
        for arguments in (["--diff", "main"], ["--commit", "HEAD"], [str(SLICE)]):
            assert _refused(review_scratch, *arguments)[0] == "git_missing"
        receipt = start_review(review_scratch, "code", *FILES)
    assert receipt["review"] == {"type": "code", "target": FILES[1]}
    assert review_scratch.wait_for_review(receipt).status == "completed"


def test_a_rules_file(review_scratch: Scratch) -> None:
    Path("binary.md").write_bytes(b"\xff\xfe\x00\xd8")
    for name, problem in (("nosuch.md", "not found"), ("binary.md", "cannot be read")):
        kind, message = _refused(review_scratch, *FILES, "--rules", name)
        assert kind == "invalid_parameter"
        assert message.startswith(f"Rules file {problem}: {name}")
    receipt = start_review(review_scratch, "code", *FILES, "--rules", RULES_FILE)
    assert review_scratch.wait_for_review(receipt).status == "completed"


@pytest.mark.parametrize(
    "recipe",
    [
        f"reviewers: [{ALIAS}, {KEYED_ALIAS}]\n",
        f"reviewers: [{ALIAS}, {OTHER_ALIAS}]\nverifiers: [{KEYED_ALIAS}]\n",
    ],
    ids=["reviewer", "verifier"],
)
def test_a_recipe_with_a_model_that_has_no_key(review_scratch: Scratch, recipe: str) -> None:
    models = Path.home() / ".config" / "squadron" / "models.toml"
    with models.open("a") as file:
        file.write(f'[aliases.{KEYED_ALIAS}]\nprofile = "openrouter"\nmodel = "vendor/a"\n')
    path = review_scratch.project / PROJECT_RECIPES_DIR / "locked.yaml"
    path.write_text(f"name: locked\n{recipe}")
    kind, message = _refused(review_scratch, str(SLICE), model="locked")
    assert kind == "missing_credential"
    assert f"'{KEYED_ALIAS}'" in message


def test_an_effort_the_model_does_not_take(review_scratch: Scratch) -> None:
    kind, message = _refused(review_scratch, str(SLICE), "--effort", "low")
    assert kind == "classification_failed"
    assert f"which effort levels {ALIAS} (stub-model) takes" in message
    assert review_scratch.model.asked == []
