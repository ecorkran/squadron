"""The case-set benchmark refuses repeat, dedupe, verifier and command recipes; the real-work report
does not (slice 435, D9; slice 953, D9; slice 957, D2)."""

from __future__ import annotations

import dataclasses
from pathlib import Path

import pytest

from squadron.config.keys import BENCHMARK_REVIEW_TIMEOUT_KEY
from squadron.metrology.models import RECORD_TYPE_RECIPE_REVIEW, MetrologyRecord
from squadron.metrology.recall_run_models import StageKind
from squadron.metrology.store import MetrologyStore
from tests.benchmark.recall.fixtures.bug_repo.build import BuiltBugRepo
from tests.benchmark.recall.support import fake_services, invoke_recall
from tests.benchmark.recall.test_real_work import (  # pyright: ignore[reportPrivateUsage]
    _dedupe,
    _deduped,
)

REPEATED = "name: x2\nreviewers: [haiku-xhigh]\nreviewer_options:\n  haiku-xhigh: {repeat: 2}\n"
VERIFIED = "name: x2\nreviewers: [haiku-xhigh, haiku]\ndedupe: haiku\nverifiers: [sol-r]\n"  # no repeat
COMMAND = (
    "name: x2\nreviewers: [sonnet-high]\nreviewer_options:\n  sonnet-high: {command: code-review}\n"
)
RECIPES = {
    "repeat: 2": REPEATED,
    "dedupe": f"{REPEATED}dedupe: haiku\n",
    "verifiers": VERIFIED,
    "command: code-review": COMMAND,
}


@pytest.mark.parametrize("key", sorted(RECIPES))
@pytest.mark.parametrize(
    "command",
    [
        ("run", "--max-cost", "1", "--call-cost", "0.01"),
        ("label",),
        ("report",),
    ],
    ids=["run", "label", "report"],
)
def test_case_set_commands_refuse_the_recipe(
    tmp_path: Path, bug_repo: BuiltBugRepo, key: str, command: tuple[str, ...]
) -> None:
    timeout = {BENCHMARK_REVIEW_TIMEOUT_KEY: 60}
    services = dataclasses.replace(fake_services(tmp_path), read_config=lambda key: timeout.get(key))
    added = invoke_recall(services, "cases", "add", str(bug_repo.case_file), "--set", "fixture")
    assert added.exit_code == 0, added.output
    recipe = tmp_path / "x2.yaml"
    recipe.write_text(RECIPES[key], encoding="utf-8")

    result = invoke_recall(
        services, command[0], "--recipe", str(recipe), "--set", "fixture", *command[1:]
    )

    assert result.exit_code == 1
    assert f"recipe 'x2' sets {key}" in " ".join(result.output.split())


def test_real_work_report_on_a_deduped_record_is_not_refused(tmp_path: Path) -> None:
    services = fake_services(tmp_path)
    record = _deduped(_dedupe(groups=1))
    envelope = MetrologyRecord(
        schema_version=1, record_type=RECORD_TYPE_RECIPE_REVIEW, recipe_review=record
    )
    MetrologyStore(tmp_path / "store").write_record(record.record_id, envelope)
    assert record.stages[-1].kind is StageKind.DEDUPE

    result = invoke_recall(services, "report", "--real-work", "--recipe", record.recipe)

    assert result.exit_code == 0, result.output
    assert "| 1.0 | 0 |" in result.output
