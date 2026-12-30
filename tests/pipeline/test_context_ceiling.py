"""Tests for the context limits, gauge and report (slice 951 D2, D3, D9)."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from squadron.config.keys import (
    CONTEXT_CEILING_TOKENS_KEY,
    CONTEXT_ROTATE_TOKENS_KEY,
)
from squadron.config.manager import set_config
from squadron.pipeline.context_ceiling import (
    ContextGauge,
    ContextLimits,
    RotationCause,
)
from squadron.pipeline.context_report import ContextReport, stamp_context
from squadron.providers.errors import ProviderError

LIMITS = ContextLimits(rotate_tokens=200, ceiling_tokens=500, warn_share=0.8)


def _gauge(*, window: int | None = 1000, limits: ContextLimits | None = LIMITS) -> ContextGauge:
    gauge = ContextGauge()
    gauge.window = window
    gauge.begin_dispatch(limits, head="aaa")
    return gauge


class TestContextLimits:
    def test_defaults_are_read(self, patch_config_paths: dict[str, Path]) -> None:
        limits = ContextLimits.from_config(".")

        assert limits == ContextLimits(rotate_tokens=200_000, ceiling_tokens=500_000, warn_share=0.8)

    def test_rotate_above_ceiling_names_both_keys(self, patch_config_paths: dict[str, Path]) -> None:
        set_config(CONTEXT_ROTATE_TOKENS_KEY, "600000")

        with pytest.raises(ProviderError) as raised:
            ContextLimits.from_config(".")

        assert CONTEXT_ROTATE_TOKENS_KEY in str(raised.value)
        assert CONTEXT_CEILING_TOKENS_KEY in str(raised.value)

    def test_equal_lines_are_accepted(self, patch_config_paths: dict[str, Path]) -> None:
        set_config(CONTEXT_ROTATE_TOKENS_KEY, "500000")

        assert ContextLimits.from_config(".").rotate_tokens == 500_000


class TestObserve:
    def test_duplicate_message_id_counts_once(self) -> None:
        gauge = _gauge()

        gauge.observe(100, "m1", enforce=True)
        gauge.observe(100, "m1", enforce=True)

        assert gauge.requests == 1
        assert gauge.tokens_sum == 100

    def test_none_message_id_counts_every_time(self) -> None:
        gauge = _gauge()

        gauge.observe(100, None, enforce=True)
        gauge.observe(100, None, enforce=True)

        assert gauge.requests == 2

    def test_counts_peak_sum_last_and_first(self) -> None:
        gauge = _gauge()

        for tokens, message_id in ((100, "a"), (180, "b"), (120, "c")):
            gauge.observe(tokens, message_id, enforce=True)

        assert gauge.first_tokens == 100
        assert gauge.peak_tokens == 180
        assert gauge.last_tokens == 120
        assert gauge.tokens_sum // gauge.requests == 133

    def test_rotate_line_sets_rotate_wanted_only(self) -> None:
        gauge = _gauge()

        gauge.observe(201, "a", enforce=True)

        assert gauge.rotate_wanted
        assert not gauge.stop_requested

    def test_at_rotate_line_is_not_past_it(self) -> None:
        gauge = _gauge()

        gauge.observe(200, "a", enforce=True)

        assert not gauge.rotate_wanted

    def test_ceiling_sets_stop_requested(self) -> None:
        gauge = _gauge()

        gauge.observe(500, "a", enforce=True)

        assert gauge.stop_requested
        assert gauge.rotate_wanted

    def test_enforce_false_counts_but_sets_no_flag(self) -> None:
        gauge = _gauge()

        gauge.observe(900, "a", enforce=False)

        assert gauge.requests == 1
        assert not gauge.rotate_wanted
        assert not gauge.stop_requested

    def test_enforce_without_limits_fails_loudly(self) -> None:
        gauge = _gauge(limits=None)

        with pytest.raises(RuntimeError, match="begin_dispatch"):
            gauge.observe(100, "a", enforce=True)


class TestWarn:
    def test_warns_once_per_connection_then_again_after_reset(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        gauge = _gauge()

        with caplog.at_level(logging.WARNING):
            gauge.observe(801, "a", enforce=False)
            gauge.observe(850, "b", enforce=False)
        assert len(caplog.records) == 1
        assert "801 tokens is past 0.8 of the 1000-token window" in caplog.text

        gauge.reset_connection()
        gauge.window = 1000
        with caplog.at_level(logging.WARNING):
            gauge.observe(900, "c", enforce=False)
        assert len(caplog.records) == 2

    def test_no_window_no_warning(self, caplog: pytest.LogCaptureFixture) -> None:
        gauge = _gauge(window=None)

        with caplog.at_level(logging.WARNING):
            gauge.observe(5000, "a", enforce=False)

        assert caplog.records == []

    def test_no_limits_no_warning(self, caplog: pytest.LogCaptureFixture) -> None:
        gauge = _gauge(limits=None)

        with caplog.at_level(logging.WARNING):
            gauge.observe(5000, "a", enforce=False)

        assert caplog.records == []


class TestLifecycle:
    def test_reset_connection_keeps_counters_and_head_unreadable_flag(self) -> None:
        gauge = _gauge()
        gauge.head_unreadable_logged = True
        gauge.observe(300, "a", enforce=True)

        gauge.reset_connection()

        assert gauge.first_tokens is None
        assert gauge.last_tokens is None
        assert gauge.window is None
        assert gauge.head is None
        assert not gauge.warn_logged
        assert gauge.requests == 1
        assert gauge.head_unreadable_logged

    def test_begin_dispatch_zeroes_counters_and_flags(self) -> None:
        gauge = _gauge()
        gauge.observe(600, "a", enforce=True)
        gauge.stopped = True
        gauge.stop_cause = RotationCause.CEILING

        gauge.begin_dispatch(LIMITS, head="bbb")

        assert gauge.head == "bbb"
        assert (gauge.requests, gauge.peak_tokens, gauge.tokens_sum) == (0, 0, 0)
        assert not (gauge.rotate_wanted or gauge.stop_requested or gauge.stopped)
        assert gauge.stop_cause is None
        gauge.observe(100, "a", enforce=True)
        assert gauge.requests == 1  # the id set was cleared too


class TestContextReport:
    def test_absorb_twice_adds_nothing(self) -> None:
        gauge = _gauge()
        gauge.observe(150, "a", enforce=True)
        report = ContextReport()

        report.absorb(gauge)
        report.absorb(gauge)

        assert (report.requests, report.tokens_sum, report.peak_tokens) == (1, 150, 150)

    def test_absorb_across_dispatches_sums_and_keeps_higher_peak(self) -> None:
        gauge = _gauge()
        report = ContextReport()
        gauge.observe(400, "a", enforce=True)
        report.absorb(gauge)
        gauge.begin_dispatch(LIMITS, head="aaa")
        gauge.observe(100, "b", enforce=True)
        gauge.observe(120, "c", enforce=True)
        report.absorb(gauge)

        assert report.requests == 3
        assert report.peak_tokens == 400
        assert report.tokens_sum == 620

    def test_to_dict_matches_the_design_block(self) -> None:
        gauge = _gauge()
        gauge.observe(150, "a", enforce=True)
        report = ContextReport(rotations=5)
        report.absorb(gauge)

        assert report.to_dict() == {
            "window_tokens": 1000,
            "rotate_tokens": 200,
            "ceiling_tokens": 500,
            "warn_tokens": 800,
            "requests": 1,
            "peak_tokens": 150,
            "mean_tokens": 150,
            "last_tokens": 150,
            "rotations": 5,
            "ceiling_rotations": 0,
        }

    def test_zero_requests_has_no_mean(self) -> None:
        assert ContextReport().to_dict()["mean_tokens"] is None

    def test_no_window_and_no_limits_give_none_fields(self) -> None:
        gauge = _gauge(window=None, limits=None)
        gauge.observe(100, "a", enforce=False)
        report = ContextReport()
        report.absorb(gauge)

        block = report.to_dict()

        for key in ("window_tokens", "rotate_tokens", "ceiling_tokens", "warn_tokens"):
            assert block[key] is None
        assert block["requests"] == 1

    def test_absorb_keeps_known_window_and_limits_when_gauge_lost_them(self) -> None:
        gauge = _gauge()
        gauge.observe(100, "a", enforce=True)
        report = ContextReport()
        report.absorb(gauge)

        gauge.reset_connection()  # a reconnect clears window and last_tokens
        gauge.limits = None
        report.absorb(gauge)

        block = report.to_dict()
        assert block["window_tokens"] == 1000
        assert block["ceiling_tokens"] == 500
        assert block["last_tokens"] == 100

    def test_add_background_sums_calls_and_is_not_in_the_block(self) -> None:
        report = ContextReport()

        report.add_background(1, 0, 2)
        report.add_background(2, 1, 0)

        assert (
            report.background_tasks_waited,
            report.background_tasks_stopped,
            report.background_shells_running,
        ) == (3, 1, 2)
        assert not any(key.startswith("background") for key in report.to_dict())

    def test_stamp_context_writes_the_block(self) -> None:
        report = ContextReport(rotations=2)
        metadata: dict[str, object] = {}

        stamp_context(metadata, report)

        assert metadata["context"] == report.to_dict()
