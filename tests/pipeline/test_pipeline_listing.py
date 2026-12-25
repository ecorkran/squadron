"""The JSON object of a pipeline (slice 481 D9)."""

from __future__ import annotations

from squadron.pipeline.loader import PipelineSource
from squadron.pipeline.models import REQUIRED_PARAM
from squadron.pipeline.pipeline_listing import pipeline_document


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
