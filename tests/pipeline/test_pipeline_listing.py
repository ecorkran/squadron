"""The JSON object of a pipeline (slice 481 D9)."""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.pipeline.loader import PipelineSource, project_pipelines_dir
from squadron.pipeline.models import REQUIRED_PARAM
from squadron.pipeline.pipeline_listing import pipeline_document, pipelines_document


def test_params_keep_their_order_and_a_required_one_has_no_default() -> None:
    params = {"slice": REQUIRED_PARAM, "model": "opus-high", "accept": "review.pass"}

    document = pipeline_document("p4", "Design a slice", PipelineSource.BUILT_IN, params)

    assert document == {
        "name": "p4",
        "description": "Design a slice",
        "source": "built-in",
        "params": [
            {"name": "slice", "required": True, "default": None},
            {"name": "model", "required": False, "default": "opus-high"},
            {"name": "accept", "required": False, "default": "review.pass"},
        ],
    }


def test_a_pipeline_without_params_has_an_empty_list() -> None:
    assert pipeline_document("x", "", PipelineSource.PROJECT, {})["params"] == []


def test_the_list_has_the_pipelines_of_the_directory_it_is_given(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    for project in ("given", "current"):
        pipelines = project_pipelines_dir(tmp_path / project)
        pipelines.mkdir(parents=True)
        (pipelines / f"of-{project}.yaml").write_text(
            "description: d\nsteps:\n  - dispatch:\n      prompt: hello\n"
        )
    monkeypatch.chdir(tmp_path / "current")

    documents = pipelines_document(tmp_path / "given")

    names = [str(document["name"]) for document in documents]
    assert names == sorted(names)
    assert "of-given" in names and "of-current" not in names
    assert {"name": "of-given", "description": "d", "source": "project", "params": []} in documents
