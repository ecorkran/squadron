"""Finding and setting an outcome in any directory (slice 483 D6)."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from squadron.documents.frontmatter import render_frontmatter_block
from squadron.metrology.review_outcome_edit import (
    OutcomeRefusedError,
    first_replaced,
    records_for,
    set_finding_outcome,
    with_outcomes,
)
from squadron.metrology.review_outcome_store import MetrologyOutcomeStore
from squadron.metrology.store import MetrologyStore
from squadron.review.outcomes.vocabulary import AuthorOutcome, OutcomeSource
from squadron.review.saved_review import SavedReview, read_saved_review
from tests.metrology.review_outcome_builders import outcome_finding, save_record
from tests.pipeline.actions.review_outcome_support import REVIEW_FILE, git, project_repo


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The project; the current directory is another one."""
    root = tmp_path / "project"
    root.mkdir()
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    return project_repo(root)


@pytest.fixture
def store(tmp_path: Path) -> MetrologyOutcomeStore:
    return MetrologyOutcomeStore(lambda: MetrologyStore(store_dir=tmp_path / "store"))


def _set(
    store: MetrologyOutcomeStore, repo: Path, number: int, review_file: str = REVIEW_FILE
) -> object:
    return set_finding_outcome(store, repo, review_file, number, AuthorOutcome.WRONG, "because")


def test_no_record_is_an_empty_list_and_a_refusal(store: MetrologyOutcomeStore, repo: Path) -> None:
    assert records_for(store, repo, REVIEW_FILE) == []
    with pytest.raises(OutcomeRefusedError, match="no outcome record for"):
        _set(store, repo, 1)


@pytest.mark.parametrize(
    ("number", "message"), [(7, "has no finding 7"), (2, "reviser's answer \\(intended: by design\\)")]
)
def test_a_refusal_leaves_the_record_unchanged(
    store: MetrologyOutcomeStore, repo: Path, number: int, message: str
) -> None:
    answered = outcome_finding(
        2, outcome=AuthorOutcome.INTENDED, source=OutcomeSource.REVISER, reason="by design"
    )
    save_record(repo, store, "rout-a", 1, outcome_finding(1), answered)
    before = store.load("rout-a")

    with pytest.raises(OutcomeRefusedError, match=message):
        _set(store, repo, number)
    assert store.load("rout-a") == before


@pytest.mark.parametrize("absolute", [False, True])
def test_the_file_is_found_from_another_directory(
    store: MetrologyOutcomeStore, repo: Path, absolute: bool
) -> None:
    save_record(repo, store, "rout-a", 1, outcome_finding(1))
    save_record(repo, store, "rout-b", 2, outcome_finding(1))
    review_file = str(repo / REVIEW_FILE) if absolute else REVIEW_FILE

    finding = _set(store, repo, 1, review_file)

    oldest, newest = records_for(store, repo, review_file)
    assert (oldest.record_id, newest.record_id) == ("rout-a", "rout-b")
    assert newest.findings == [finding]
    assert newest.findings[0].outcome is AuthorOutcome.WRONG
    assert oldest.findings[0].outcome is AuthorOutcome.UNANSWERED


def test_threads_that_set_different_findings_lose_none(
    store: MetrologyOutcomeStore, repo: Path
) -> None:
    numbers = range(1, 6)
    save_record(repo, store, "rout-a", 1, *(outcome_finding(n) for n in numbers))
    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(lambda n: _set(store, repo, n), numbers))
    (record,) = records_for(store, repo, REVIEW_FILE)
    assert [f.outcome for f in record.findings] == [AuthorOutcome.WRONG] * 5


# --- a file that a later review replaced (#417) ---


def test_a_finding_the_file_no_longer_has_is_refused(store: MetrologyOutcomeStore, repo: Path) -> None:
    save_record(repo, store, "rout-a", 1, outcome_finding(1))
    before = store.load("rout-a")
    _review(repo, REVIEW_FILE, None)  # a review that passed opens no record

    with pytest.raises(OutcomeRefusedError, match="no longer has finding 1"):
        _set(store, repo, 1)
    assert store.load("rout-a") == before


def test_text_added_after_the_review_does_not_count_as_replaced(
    store: MetrologyOutcomeStore, repo: Path
) -> None:
    save_record(repo, store, "rout-a", 1, outcome_finding(1))
    _review(repo, REVIEW_FILE, None, "title 1")
    path = repo / REVIEW_FILE
    path.write_text(path.read_text(encoding="utf-8") + "\n## Resolution\n", encoding="utf-8")

    _set(store, repo, 1)

    (record,) = records_for(store, repo, REVIEW_FILE)
    assert first_replaced(record, repo) is None
    assert record.findings[0].outcome is AuthorOutcome.WRONG


def test_a_split_reviews_finding_is_looked_for_in_its_own_part(
    store: MetrologyOutcomeStore, repo: Path
) -> None:
    parts = [_PART.format(1), _PART.format(2)]
    findings = [
        outcome_finding(n, finding_id="F001", title="same", input_file=source)
        for n, source in enumerate(("a.md", "b.md"), 1)
    ]
    save_record(repo, store, "rout-a", 1, *findings, review_files=parts)
    _review(repo, parts[0], "a.md", "same")
    _review(repo, parts[1], "b.md", "same")

    _set(store, repo, 2, parts[0])
    _review(repo, parts[1], "b.md")  # reviewed again, and passed

    with pytest.raises(OutcomeRefusedError, match="no longer has finding 2"):
        _set(store, repo, 2, parts[0])
    (record,) = records_for(store, repo, parts[0])
    assert record.findings[1].outcome is AuthorOutcome.WRONG
    assert first_replaced(record, repo) == 2


def test_a_file_that_is_not_a_review_is_refused(store: MetrologyOutcomeStore, repo: Path) -> None:
    save_record(repo, store, "rout-a", 1, outcome_finding(1))
    _review(repo, REVIEW_FILE, None)
    (repo / REVIEW_FILE).write_text("notes\n", encoding="utf-8")
    with pytest.raises(OutcomeRefusedError, match="not a saved Markdown review"):
        _set(store, repo, 1)


# --- with_outcomes (483 D7) ---

_PART = "project-documents/user/reviews/1-review.tasks.x.part-{}.md"


def _review(repo: Path, review_file: str, source: str | None, *titles: str) -> SavedReview:
    """A saved review of *source* with one finding per title, numbered from ``F001``."""
    path = repo / review_file
    path.parent.mkdir(parents=True, exist_ok=True)
    findings = [
        {"id": f"F{n:03d}", "severity": "concern", "category": "bug", "summary": title}
        for n, title in enumerate(titles, 1)
    ]
    front = {"docType": "review", "sourceDocument": source, "findings": findings}
    path.write_text(render_frontmatter_block(front) + "\n\nThe text.\n", encoding="utf-8")
    return read_saved_review(path)


def _numbers(review: SavedReview) -> list[object]:
    return [f["outcome"] and f["outcome"]["number"] for f in review["findings"]]


def test_no_record_leaves_every_outcome_null(store: MetrologyOutcomeStore, repo: Path) -> None:
    review = with_outcomes(_review(repo, REVIEW_FILE, None, "title 1"), store, repo)
    assert _numbers(review) == [None]
    assert review["outcomes_error"] is None


def test_the_newest_record_gives_the_outcomes(store: MetrologyOutcomeStore, repo: Path) -> None:
    save_record(repo, store, "rout-a", 1, outcome_finding(1), outcome_finding(3))
    save_record(repo, store, "rout-b", 2, outcome_finding(1), outcome_finding(3, title="a  b\nc"))
    review = with_outcomes(_review(repo, REVIEW_FILE, None, "title 1", "a note", "a b c"), store, repo)
    assert _numbers(review) == [1, None, 3]
    newest = records_for(store, repo, REVIEW_FILE)[-1]
    assert review["findings"][0]["outcome"] == newest.findings[0].model_dump(mode="json")


@pytest.mark.parametrize("absolute", [False, True])
def test_a_part_gets_only_its_own_outcomes(
    store: MetrologyOutcomeStore, repo: Path, absolute: bool
) -> None:
    sources = [f"{repo}/{name}" if absolute else name for name in ("a.md", "b.md")]
    save_record(
        repo,
        store,
        "rout-a",
        1,
        *(
            outcome_finding(n, finding_id="F001", title="same", input_file=source)
            for n, source in enumerate(sources, 1)
        ),
        review_files=[_PART.format(1), _PART.format(2)],
    )
    for number, name in enumerate(("a.md", "b.md"), 1):
        review = _review(repo, _PART.format(number), name, "same")
        assert _numbers(with_outcomes(review, store, repo)) == [number]


def test_a_file_a_later_review_overwrote_gets_none(store: MetrologyOutcomeStore, repo: Path) -> None:
    save_record(repo, store, "rout-a", 1, outcome_finding(1))
    review = with_outcomes(_review(repo, REVIEW_FILE, None, "another title"), store, repo)
    assert _numbers(review) == [None]


def test_a_project_without_an_identity_gives_the_reason(
    store: MetrologyOutcomeStore, tmp_path: Path
) -> None:
    bare = tmp_path / "bare"
    bare.mkdir()
    git(bare, "init")
    review = with_outcomes(_review(bare, REVIEW_FILE, None, "title 1"), store, bare)
    assert _numbers(review) == [None]
    assert review["outcomes_error"]
    assert review["text"] == "The text.\n"
