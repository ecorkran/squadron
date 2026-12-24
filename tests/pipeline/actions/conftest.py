"""Shared fixtures for the pipeline action tests."""

from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def mocked_reviews_run_one_reviewer(single_reviewer_code_default: None) -> None:
    """These tests mock the single-model review call."""
