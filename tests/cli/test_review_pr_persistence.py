"""PR review persistence: where it lands, and whose commit it records (383).

No test here needs ``gh``, network, or auth — the code host is faked, as it is
in ``test_review_pr.py``. What is being tested is the persistence decision, not
the fetch.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from unittest.mock import patch

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands.review_pr import PrTarget
from squadron.codehost.models import PullRequestRecord
from squadron.review.persistence import SaveTargetProtocol
from squadron.review.rules import RulesSource

#: Deliberately unlike any real local HEAD, so a test that passes by
#: coincidence is impossible to write.
_PR_HEAD_SHA = "1111111111111111111111111111111111111111"


def _record(number: int = 42) -> PullRequestRecord:
    return PullRequestRecord(
        host="github.com",
        owner="ecorkran",
        repository="squadron",
        number=number,
        base_ref="main",
        head_ref="feature-branch",
        head_sha=_PR_HEAD_SHA,
        url=f"https://github.com/ecorkran/squadron/pull/{number}",
    )


class TestPrTargetShape:
    """The target's own answers, independent of any save."""

    def test_it_satisfies_the_persistence_protocol(self) -> None:
        """Structural conformance is the whole reason review/ never names it."""
        target = PrTarget(_record(), RulesSource.PROJECT, qualify=False)

        assert isinstance(target, SaveTargetProtocol)

    def test_stem_is_pr_keyed_with_no_slice_segment(self) -> None:
        """A PR has no slice name, and the title is not an identifier.

        Deriving a name from the PR title would produce an identifier that
        changes whenever someone edits the title, silently orphaning the
        previous artifact (D3).
        """
        target = PrTarget(_record(83), RulesSource.PROJECT, qualify=False)

        assert target.filename_stem("code") == "pr-83-review.code"

    def test_unqualified_stem_carries_no_owner_or_repository(self) -> None:
        """A repository-scoped directory already says whose PR this is (926, D1)."""
        stem = PrTarget(_record(83), RulesSource.PROJECT, qualify=False).filename_stem("code")

        assert stem == "pr-83-review.code"
        assert "ecorkran" not in stem
        assert "squadron" not in stem

    def test_qualified_stem_appends_owner_and_repository(self) -> None:
        """A shared directory needs the qualifier; host is dropped (926, D2)."""
        stem = PrTarget(_record(83), RulesSource.PROJECT, qualify=True).filename_stem("code")

        assert stem == "pr-83-review.code.ecorkran-squadron"

    def test_pr_source_is_never_a_local_document(self) -> None:
        """The source is the PR's URL, so no blob is stamped from the operator's tree (#374)."""
        target = PrTarget(_record(83), RulesSource.PROJECT, qualify=False)

        assert target.local_document(target.source_document()) is None

    def test_stem_never_uses_the_worktree_path_key(self) -> None:
        """``path_key`` stays the scratch worktree's name only (926, D3)."""
        record = _record(83)
        for qualify in (False, True):
            stem = PrTarget(record, RulesSource.PROJECT, qualify=qualify).filename_stem("code")
            assert record.path_key not in stem

    @pytest.mark.parametrize("qualify", [False, True])
    def test_stem_carries_no_character_a_path_cannot(self, qualify: bool) -> None:
        stem = PrTarget(_record(), RulesSource.PROJECT, qualify=qualify).filename_stem("code")

        assert "/" not in stem
        assert "#" not in stem

    def test_stem_never_begins_with_a_digit(self) -> None:
        """What keeps ``{index}-review.*`` consumers from matching (D4).

        ``locate_review`` and metrology capture both build their glob from an
        ``int``, so a non-numeric prefix cannot match by construction. This
        pins the property those consumers rely on.
        """
        for qualify in (False, True):
            stem = PrTarget(_record(42), RulesSource.PROJECT, qualify=qualify).filename_stem("code")
            assert not stem[0].isdigit()

    def test_frontmatter_carries_the_pr_and_no_slice_key(self) -> None:
        fields = PrTarget(_record(), RulesSource.PROJECT, qualify=False).frontmatter_fields()

        assert "slice" not in fields
        assert fields["pr"] == {
            "host": "github.com",
            "owner": "ecorkran",
            "repository": "squadron",
            "number": 42,
            "url": "https://github.com/ecorkran/squadron/pull/42",
        }

    def test_source_document_is_the_pr_url(self) -> None:
        target = PrTarget(_record(), RulesSource.PROJECT, qualify=False)

        assert target.source_document() == "https://github.com/ecorkran/squadron/pull/42"

    def test_rules_source_is_carried_for_the_artifact(self) -> None:
        """Resolved once, during the run that used it — not re-derived later."""
        target = PrTarget(_record(), RulesSource.TEMPLATE, qualify=False)

        assert target.rules_source is RulesSource.TEMPLATE


class TestReviewedShaIsThePullRequests:
    """The single easiest thing in this slice to get wrong (D3)."""

    def test_sha_is_the_records_head_not_the_operators(self, tmp_path: Path) -> None:
        """Set up an operator HEAD that differs, so coincidence cannot pass this.

        ``save_review_result`` used to stamp ``resolve_reviewed_sha(".")`` —
        the process working directory. On a PR review that is the operator's
        own tree: a real commit, plausible-looking, and unrelated to what was
        reviewed. 384's staleness check compares this field against the live PR
        head, so a wrong value reads as "up to date".
        """
        subprocess.run(["git", "init"], cwd=tmp_path, capture_output=True, check=True)
        subprocess.run(
            ["git", "config", "user.email", "t@t.com"], cwd=tmp_path, capture_output=True, check=True
        )
        subprocess.run(
            ["git", "config", "user.name", "T"], cwd=tmp_path, capture_output=True, check=True
        )
        (tmp_path / "f.txt").write_text("operator tree")
        subprocess.run(["git", "add", "-A"], cwd=tmp_path, capture_output=True, check=True)
        subprocess.run(
            ["git", "commit", "-m", "operator"], cwd=tmp_path, capture_output=True, check=True
        )
        operator_head = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=tmp_path, capture_output=True, text=True, check=True
        ).stdout.strip()

        target = PrTarget(_record(), RulesSource.PROJECT, qualify=False)

        assert target.reviewed_sha() == _PR_HEAD_SHA
        assert target.reviewed_sha() != operator_head

    def test_the_target_never_consults_the_working_directory(self) -> None:
        """Asserted by mechanism, not just by value.

        A target that happened to return the right sha while still shelling out
        to git would reintroduce the bug the moment the trees coincided.
        """
        with patch("squadron.review.persistence.resolve_reviewed_sha") as resolver:
            sha = PrTarget(_record(), RulesSource.PROJECT, qualify=False).reviewed_sha()

        assert sha == _PR_HEAD_SHA
        resolver.assert_not_called()


class TestSliceLessCodeReviewStillRefuses:
    """NOT_PERSISTABLE keeps the meaning it always had (D8)."""

    def test_a_code_review_with_no_slice_is_still_not_persistable(self, tmp_path: Path) -> None:
        """383 deleted the PR stub, not the outcome it borrowed.

        ``sq review code`` with no slice number has nothing to name an artifact
        under, which is the case NOT_PERSISTABLE describes. A PR review always
        has a target and never reaches it.
        """
        runner = CliRunner()

        result = runner.invoke(
            app,
            ["review", "code", "--diff", "HEAD~1", "--cwd", str(tmp_path)],
        )

        # Either the slice-less refusal or an earlier scope/git failure — what
        # must not happen is a silent success that writes nothing.
        assert result.exit_code != 0


@pytest.mark.parametrize("review_type", ["code", "slice", "arch", "json"])
def test_stem_varies_only_by_review_type(review_type: str) -> None:
    """The type is the only part of the stem the target does not fix.

    ``json`` stands in for ``--json`` runs: the extension is appended by
    persistence, so the stem must come out the same shape for them too.
    """
    unqualified = PrTarget(_record(7), RulesSource.PROJECT, qualify=False)
    qualified = PrTarget(_record(7), RulesSource.PROJECT, qualify=True)

    assert unqualified.filename_stem(review_type) == f"pr-7-review.{review_type}"
    assert qualified.filename_stem(review_type) == f"pr-7-review.{review_type}.ecorkran-squadron"


class TestSavedJsonCarriesPrIdentity:
    """387 D14: a PR review's JSON names the PR, the reviewed sha and each finding's text."""

    def test_json_fields_are_the_pr_and_its_reviewed_sha(self) -> None:
        fields = PrTarget(_record(), RulesSource.PROJECT, qualify=False).json_fields()

        assert fields == {
            "pr": {
                "host": "github.com",
                "owner": "ecorkran",
                "repository": "squadron",
                "number": 42,
                "url": "https://github.com/ecorkran/squadron/pull/42",
            },
            "reviewed_sha": _PR_HEAD_SHA,
        }

    @pytest.mark.parametrize(
        ("recipe_complete", "expected"), [(None, True), (True, True), (False, False)]
    )
    def test_a_json_review_file_says_whether_the_review_is_complete(
        self,
        cli_runner: CliRunner,
        patched_host: dict[str, object],
        pr_review_repo: Path,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        recipe_complete: bool | None,
        expected: bool,
    ) -> None:
        """A single-model review has no recipe; a recipe says for itself (389 D5)."""
        from squadron.review.models import RecipeReviewInfo
        from tests.cli.pr_post_support import arm, stub_review_result

        recipe = (
            None
            if recipe_complete is None
            else RecipeReviewInfo(name="duo", complete=recipe_complete, stage_section="")
        )
        result = stub_review_result(recipe=recipe)

        def _fake(*_args: object, **kwargs: object) -> object:
            kwargs["persist"].run(result)  # type: ignore[attr-defined]
            return result

        monkeypatch.setattr("squadron.cli.commands.review_pr._run_review_command", _fake)
        out = tmp_path / "saved"
        arm(patched_host)
        run = cli_runner.invoke(
            app, ["review", "pr", "83", "--no-tools", "--json", "--reviews-dir", str(out)]
        )

        assert run.exit_code == 0, run.output
        (saved,) = out.glob("pr-83-review.code*.json")
        assert json.loads(saved.read_text())["complete"] is expected

    def test_a_json_review_file_carries_pr_reviewed_sha_and_descriptions(
        self,
        cli_runner: CliRunner,
        patched_host: dict[str, object],
        pr_review_repo: Path,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        """Through the command, so ``_save_pr`` is what passes the fields."""
        from squadron.review.models import ReviewFinding, Severity, Verdict
        from tests.cli.pr_post_support import HEAD_SHA, arm, stub_review_result

        finding = ReviewFinding(
            severity=Severity.CONCERN,
            title="missing guard",
            description="The input is never checked.",
            category="logic",
            location="src/a.py:1",
        )
        result = stub_review_result(verdict=Verdict.CONCERNS, findings=[finding])

        def _fake(*_args: object, **kwargs: object) -> object:
            persist = kwargs["persist"]
            persist.run(result)  # type: ignore[attr-defined]
            return result

        monkeypatch.setattr("squadron.cli.commands.review_pr._run_review_command", _fake)
        out = tmp_path / "saved"
        arm(patched_host)
        run = cli_runner.invoke(
            app, ["review", "pr", "83", "--no-tools", "--json", "--reviews-dir", str(out)]
        )

        assert run.exit_code == 0, run.output
        (saved,) = out.glob("pr-83-review.code*.json")
        data = json.loads(saved.read_text())
        assert data["pr"]["number"] == 83
        assert data["reviewed_sha"] == HEAD_SHA
        assert [f["description"] for f in data["structured_findings"]] == [
            "The input is never checked."
        ]


class TestSaveJsonFields:
    def _result(self) -> object:
        from tests.cli.pr_post_support import stub_review_result

        return stub_review_result()

    def test_a_slice_target_json_has_no_pr_keys(self, tmp_path: Path) -> None:
        from squadron.review.persistence import save_review_result

        path = save_review_result(
            self._result(),  # type: ignore[arg-type]
            "arch",
            {"index": 118, "slice_name": "composed-workflows"},  # type: ignore[arg-type]
            as_json=True,
            reviews_dir=tmp_path,
        )
        data = json.loads(path.read_text())

        for key in ("pr", "reviewed_sha", "targetKind", "slice"):
            assert key not in data

    def test_a_key_the_review_already_has_is_refused(self, tmp_path: Path) -> None:
        from squadron.review.persistence import save_review_result

        target = PrTarget(_record(), RulesSource.PROJECT, qualify=False)
        out = tmp_path / "out"
        with pytest.raises(ValueError, match="verdict"):
            save_review_result(
                self._result(),  # type: ignore[arg-type]
                "code",
                as_json=True,
                reviews_dir=out,
                target=target,
                json_fields={"verdict": "PASS"},
            )
        assert list(out.iterdir()) == []

    def test_json_fields_do_not_reach_the_markdown(self, tmp_path: Path) -> None:
        from squadron.review.persistence import save_review_result

        target = PrTarget(_record(), RulesSource.PROJECT, qualify=False)
        path = save_review_result(
            self._result(),  # type: ignore[arg-type]
            "code",
            as_json=False,
            reviews_dir=tmp_path,
            target=target,
            json_fields={"reviewed_sha_json_only": "x"},
        )

        assert "reviewed_sha_json_only" not in path.read_text()
