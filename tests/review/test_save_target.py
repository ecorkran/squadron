"""The four questions each save target answers (slice 383, D1).

Separate assertions per implementation rather than one combined test: these
three targets exist precisely because they answer the same questions
differently, and a table-driven test would obscure which one regressed.

The stems here duplicate the literals pinned in
``test_persistence_migration.py``. That is deliberate — those pin what the
*pre-migration code* produced, these pin what the *new implementations*
produce, and the migration's whole claim is that the two agree. Deriving one
from the other would make them agree by construction and prove nothing.
"""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

import pytest

from squadron.project_rules.conventions import ConventionsSource
from squadron.review.models import ReviewFinding, ReviewResult, Severity, Verdict
from squadron.review.persistence import (
    SaveTargetProtocol,
    SliceInfo,
    format_review_markdown,
    save_review_result,
)
from squadron.review.reviews_dir import unnamed_reviews_dir
from squadron.review.rules import RulesSource
from squadron.review.save_target import (
    ArchTarget,
    SaveTarget,
    SliceTarget,
    StepTarget,
    UnnamedTarget,
)
from squadron.review.saved_review import read_saved_review

_SHA = "0f1e2d3c4b5a69788796a5b4c3d2e1f00f1e2d3c"
_REVIEW_ID = "review-20261224-code-1a2b3c4d"


def _slice_info() -> SliceInfo:
    return SliceInfo(
        index=146,
        name="review-and-checkpoint-actions",
        slice_name="review-and-checkpoint-actions",
        design_file="project-documents/user/slices/146-slice.md",
        task_files=["146-tasks.review-and-checkpoint-actions.md"],
        arch_file="project-documents/user/architecture/140-arch.md",
        project="squadron",
    )


class TestSliceTarget:
    def test_stem_reproduces_todays_slice_naming(self) -> None:
        target = SliceTarget(_slice_info())

        assert target.filename_stem("code") == "146-review.code.review-and-checkpoint-actions"

    def test_frontmatter_carries_the_slice_name(self) -> None:
        assert SliceTarget(_slice_info()).frontmatter_fields() == {
            "slice": "review-and-checkpoint-actions",
            "targetKind": "slice",
            # NONE, not absent: the constructor's default says "no rules
            # source was threaded here", which is a different claim from
            # "rules came from nowhere" only in that it is explicit.
            "rulesSource": "none",
        }

    def test_frontmatter_reports_the_rules_source_it_was_given(self) -> None:
        """Written on every review, not only PR reviews (D6)."""
        fields = SliceTarget(_slice_info(), rules_source=RulesSource.PROJECT).frontmatter_fields()

        assert fields["rulesSource"] == "project"

    def test_source_document_is_the_design_file(self) -> None:
        assert (
            SliceTarget(_slice_info()).source_document() == "project-documents/user/slices/146-slice.md"
        )

    def test_source_document_is_none_when_the_slice_has_no_design_file(self) -> None:
        """A slice with no design file names no source document rather than "" ."""
        info = _slice_info()
        info["design_file"] = None

        assert SliceTarget(info).source_document() is None

    def test_wrapped_record_stays_reachable(self) -> None:
        """``SliceInfo`` keeps its other consumers; the target wraps, never replaces."""
        info = _slice_info()

        assert SliceTarget(info).slice_info is info

    def test_reviewed_sha_comes_from_git(self) -> None:
        with patch("squadron.review.save_target.resolve_reviewed_sha", return_value=_SHA) as m:
            assert SliceTarget(_slice_info(), cwd="/repo").reviewed_sha() == _SHA
        m.assert_called_once_with("/repo")


class TestArchTarget:
    _ARCH = "project-documents/user/architecture/380-arch.pull-request-workflow.md"

    def test_stem_reproduces_todays_arch_naming(self) -> None:
        target = ArchTarget(380, self._ARCH)

        assert target.filename_stem("arch") == "380-review.arch.pull-request-workflow"

    def test_name_falls_back_to_the_whole_stem_without_a_dotted_segment(self) -> None:
        """``_arch_slice_info`` split on the first dot and kept the remainder.

        ``Path.stem`` has already removed ``.md``, so ``380-arch.md`` arrives
        here as ``380-arch`` — no dot left, and the whole stem is the name. The
        numeric prefix survives into ``slice:`` for such a document; faithful to
        the pre-migration fabrication, which did exactly this.
        """
        target = ArchTarget(380, "project-documents/user/architecture/380-arch.md")

        assert target.arch_name == "380-arch"

    def test_frontmatter_carries_the_arch_name_as_slice(self) -> None:
        """Faithful to the pre-migration fabrication, not to what is true.

        An arch review is not about a slice, but the fabricated ``SliceInfo``
        put the document name in ``slice:`` and byte-identity requires
        reproducing that. ``targetKind`` is what eventually makes the
        distinction readable (D4, Task 8).
        """
        assert ArchTarget(380, self._ARCH).frontmatter_fields() == {
            "slice": "pull-request-workflow",
            "targetKind": "arch",
            "rulesSource": "none",
        }

    def test_source_document_is_the_arch_file(self) -> None:
        assert ArchTarget(380, self._ARCH).source_document() == self._ARCH

    def test_reviewed_sha_comes_from_git(self) -> None:
        with patch("squadron.review.save_target.resolve_reviewed_sha", return_value=_SHA) as m:
            assert ArchTarget(380, self._ARCH, cwd="/repo").reviewed_sha() == _SHA
        m.assert_called_once_with("/repo")


class TestStepTarget:
    def test_stem_reproduces_todays_step_keyed_naming(self) -> None:
        target = StepTarget("review-code", 3)

        assert target.filename_stem("code") == "3-review.code.review-code"

    def test_frontmatter_carries_the_unknown_fallback(self) -> None:
        """The step path rendered with no ``SliceInfo``, so ``slice`` read ``unknown``."""
        assert StepTarget("review-code", 3).frontmatter_fields() == {
            "slice": "unknown",
            "targetKind": "step",
            "rulesSource": "none",
        }

    def test_names_no_source_document(self) -> None:
        """The step path passes its input explicitly; the target claims none."""
        assert StepTarget("review-code", 3).source_document() is None

    def test_reviewed_sha_comes_from_git(self) -> None:
        with patch("squadron.review.save_target.resolve_reviewed_sha", return_value=_SHA) as m:
            assert StepTarget("review-code", 3, cwd="/repo").reviewed_sha() == _SHA
        m.assert_called_once_with("/repo")


class TestUnnamedTarget:
    """A background review without a slice, an initiative or a pull request (484 D5)."""

    _DOCUMENT = "notes/design.md"

    def test_the_file_is_named_after_the_review(self) -> None:
        assert UnnamedTarget(_REVIEW_ID).filename_stem("code") == _REVIEW_ID

    def test_frontmatter_has_no_slice(self) -> None:
        assert UnnamedTarget(_REVIEW_ID, rules_source=RulesSource.PROJECT).frontmatter_fields() == {
            "targetKind": "unnamed",
            "rulesSource": "project",
        }

    def test_source_document_is_the_reviewed_document(self) -> None:
        assert UnnamedTarget(_REVIEW_ID, self._DOCUMENT).source_document() == self._DOCUMENT
        assert UnnamedTarget(_REVIEW_ID).source_document() is None

    def test_it_has_no_heading_label(self) -> None:
        assert UnnamedTarget(_REVIEW_ID).heading_label() is None

    def test_reviewed_sha_comes_from_git(self) -> None:
        with patch("squadron.review.save_target.resolve_reviewed_sha", return_value=_SHA) as m:
            assert UnnamedTarget(_REVIEW_ID, cwd="/repo").reviewed_sha() == _SHA
        m.assert_called_once_with("/repo")

    @staticmethod
    def _save(document: str | None, *, as_json: bool = False) -> Path:
        result = ReviewResult(
            verdict=Verdict.CONCERNS,
            findings=[ReviewFinding(severity=Severity.CONCERN, title="Too long", description="Cut.")],
            raw_output="",
            template_name="code",
            input_files={},
        )
        return save_review_result(
            result,
            "code",
            as_json=as_json,
            reviews_dir=unnamed_reviews_dir(),
            target=UnnamedTarget(_REVIEW_ID, document),
            project_name="demo",
        )

    @pytest.mark.parametrize("with_document", [True, False])
    def test_a_saved_one_reads_back(self, tmp_path: Path, with_document: bool) -> None:
        document = tmp_path / "design.md"
        document.write_text("# Design\n")
        path = self._save(str(document) if with_document else None)

        assert path == Path.home() / ".config/squadron/reviews/unnamed" / f"{_REVIEW_ID}.md"
        saved = read_saved_review(path)
        assert (saved["review_type"], saved["verdict"]) == ("code", "CONCERNS")
        assert saved["source_document"] == (str(document) if with_document else None)
        assert [finding["summary"] for finding in saved["findings"]] == ["Too long"]
        front = path.read_text().split("\n---\n", 1)[0].splitlines()
        assert "targetKind: unnamed" in front
        assert not any(line.startswith("slice:") for line in front)

    def test_as_json_only_the_ending_differs(self) -> None:
        path = self._save(None, as_json=True)
        assert path.name == f"{_REVIEW_ID}.json"
        assert json.loads(path.read_text())["verdict"] == "CONCERNS"


class TestProtocolConformance:
    """Structural conformance, so a drifting implementation fails here first."""

    def test_every_implementation_satisfies_the_protocol(self) -> None:
        targets: list[SaveTarget] = [
            SliceTarget(_slice_info()),
            ArchTarget(380, "project-documents/user/architecture/380-arch.x.md"),
            StepTarget("review-code", 3),
            UnnamedTarget(_REVIEW_ID),
        ]

        for target in targets:
            assert isinstance(target, SaveTarget)

    def test_every_implementation_satisfies_the_persistence_side_protocol(self) -> None:
        """The protocol is declared twice; this is what keeps the copies honest.

        ``persistence.py`` cannot import ``save_target`` — that module already
        imports ``SliceInfo`` and ``resolve_reviewed_sha`` from it, so the type
        import would close a cycle. It therefore declares its own structural
        copy. Duplication is only safe while both copies describe the same
        shape, so a method added to one and not the other fails here rather
        than surfacing as an unexplained type error at a call site.
        """
        targets: list[SaveTargetProtocol] = [
            SliceTarget(_slice_info()),
            ArchTarget(380, "project-documents/user/architecture/380-arch.x.md"),
            StepTarget("review-code", 3),
            UnnamedTarget(_REVIEW_ID),
        ]

        for target in targets:
            assert isinstance(target, SaveTargetProtocol)

    def test_the_two_declarations_name_the_same_methods(self) -> None:
        """Shape equality, not just per-implementation conformance.

        ``isinstance`` against a runtime-checkable Protocol only checks method
        *presence* on the instance, so both assertions above would still pass
        if one declaration grew a method no implementation has yet. Comparing
        the declared members catches that.
        """
        declared = {name for name in SaveTarget.__protocol_attrs__}
        persistence_side = {name for name in SaveTargetProtocol.__protocol_attrs__}

        assert declared == persistence_side

    def test_the_protocol_does_not_ask_for_a_reviews_directory(self) -> None:
        """D1's deliberate omission, pinned.

        The directory depends on the invocation rather than the target, so it
        stays a ``save_review_result`` parameter. A fourth method here would
        make every implementation carry a value it cannot answer for.
        """
        assert not hasattr(SliceTarget(_slice_info()), "reviews_dir")


class TestConventionsSourceFrontmatter:
    """Slice 935 D7: every target kind's artifact carries conventionsSource after rulesSource."""

    @staticmethod
    def _frontmatter(target: SaveTarget, conventions: ConventionsSource | None) -> list[str]:
        result = ReviewResult(
            verdict=Verdict.PASS,
            findings=[],
            raw_output="",
            template_name="slice",
            input_files={},
            conventions_source=conventions,
        )
        with patch("squadron.review.save_target.resolve_reviewed_sha", return_value=_SHA):
            markdown = format_review_markdown(result, "slice", target=target)
        return markdown.split("\n---\n", 1)[0].splitlines()

    @pytest.mark.parametrize(
        "target",
        [
            SliceTarget(_slice_info()),
            ArchTarget(380, "project-documents/user/architecture/380-arch.pull-request-workflow.md"),
            StepTarget("review-code", 3),
            UnnamedTarget(_REVIEW_ID),
        ],
        ids=["slice", "arch", "step", "unnamed"],
    )
    def test_written_next_to_rules_source(self, target: SaveTarget) -> None:
        lines = self._frontmatter(target, ConventionsSource.AGENTS_MD)
        rules_at = lines.index("rulesSource: none")
        assert lines[rules_at + 1] == "conventionsSource: AGENTS.md"

    def test_none_is_written_as_none(self) -> None:
        lines = self._frontmatter(SliceTarget(_slice_info()), ConventionsSource.NONE)
        assert "conventionsSource: none" in lines

    def test_project_rules_lists_selected_rules(self) -> None:
        result = ReviewResult(
            verdict=Verdict.PASS,
            findings=[],
            raw_output="",
            template_name="code",
            input_files={},
            conventions_source=ConventionsSource.AGENTS_MD,
            project_rules=["python.md", "testing.md"],
        )
        with patch("squadron.review.save_target.resolve_reviewed_sha", return_value=_SHA):
            markdown = format_review_markdown(result, "code", target=SliceTarget(_slice_info()))
        lines = markdown.split("\n---\n", 1)[0].splitlines()
        at = lines.index("conventionsSource: AGENTS.md")
        assert lines[at + 1] == "projectRules: [python.md, testing.md]"

    def test_absent_when_no_review_ran(self) -> None:
        lines = self._frontmatter(SliceTarget(_slice_info()), None)
        assert not any(line.startswith("conventionsSource") for line in lines)
