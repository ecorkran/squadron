"""The context ceiling failure kind's stamp (slice 951 D8)."""

from __future__ import annotations

from squadron.pipeline.failure_kind import FAILURE_KIND_KEY, FailureKind, context_ceiling_stamp
from squadron.providers.errors import BudgetExhaustedError, ContextCeilingError, ProviderError


def test_stamps_a_context_ceiling_error() -> None:
    stamp = context_ceiling_stamp(ContextCeilingError("first request over the ceiling"))

    assert stamp == {FAILURE_KIND_KEY: FailureKind.CONTEXT_CEILING.value}


def test_other_errors_get_no_stamp() -> None:
    assert context_ceiling_stamp(ProviderError("boom")) == {}
    assert context_ceiling_stamp(BudgetExhaustedError("budget")) == {}
    assert context_ceiling_stamp(ValueError("not a provider error")) == {}
