"""Benchmark config keys: registered default and override."""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.config.keys import (
    BENCHMARK_AUTH_PROBE_TIMEOUT_KEY,
    BENCHMARK_INSTALL_TIMEOUT_KEY,
    BENCHMARK_PLANNED_SAMPLES_KEY,
    BENCHMARK_PUBLIC_PULL_TIMEOUT_KEY,
    BENCHMARK_QUALIFICATION_REPEATS_KEY,
    BENCHMARK_RECALL_FETCH_TIMEOUT_KEY,
    BENCHMARK_SUITE_TIMEOUT_KEY,
    CONFIG_KEYS,
)
from squadron.config.manager import (
    get_positive_int_config,
    set_config,
)


def test_auth_probe_timeout_default(patch_config_paths: dict[str, Path]) -> None:
    key = CONFIG_KEYS[BENCHMARK_AUTH_PROBE_TIMEOUT_KEY]
    assert key.type_ is int
    assert get_positive_int_config(BENCHMARK_AUTH_PROBE_TIMEOUT_KEY) == 120


def test_auth_probe_timeout_override(patch_config_paths: dict[str, Path]) -> None:
    set_config(BENCHMARK_AUTH_PROBE_TIMEOUT_KEY, "45")
    assert get_positive_int_config(BENCHMARK_AUTH_PROBE_TIMEOUT_KEY) == 45


def test_install_timeout_default_and_override(patch_config_paths: dict[str, Path]) -> None:
    assert CONFIG_KEYS[BENCHMARK_INSTALL_TIMEOUT_KEY].type_ is int
    assert get_positive_int_config(BENCHMARK_INSTALL_TIMEOUT_KEY) == 900
    set_config(BENCHMARK_INSTALL_TIMEOUT_KEY, "30")
    assert get_positive_int_config(BENCHMARK_INSTALL_TIMEOUT_KEY) == 30


def test_suite_timeout_default_and_override(patch_config_paths: dict[str, Path]) -> None:
    assert CONFIG_KEYS[BENCHMARK_SUITE_TIMEOUT_KEY].type_ is int
    assert get_positive_int_config(BENCHMARK_SUITE_TIMEOUT_KEY) == 1800
    set_config(BENCHMARK_SUITE_TIMEOUT_KEY, "30")
    assert get_positive_int_config(BENCHMARK_SUITE_TIMEOUT_KEY) == 30


def test_public_pull_timeout_default_and_override(patch_config_paths: dict[str, Path]) -> None:
    assert CONFIG_KEYS[BENCHMARK_PUBLIC_PULL_TIMEOUT_KEY].type_ is int
    assert get_positive_int_config(BENCHMARK_PUBLIC_PULL_TIMEOUT_KEY) == 3600
    set_config(BENCHMARK_PUBLIC_PULL_TIMEOUT_KEY, "60")
    assert get_positive_int_config(BENCHMARK_PUBLIC_PULL_TIMEOUT_KEY) == 60


@pytest.mark.parametrize(
    ("key", "default"),
    [
        (BENCHMARK_QUALIFICATION_REPEATS_KEY, 3),
        (BENCHMARK_PLANNED_SAMPLES_KEY, 3),
    ],
)
def test_positive_int_keys_default_and_override(
    patch_config_paths: dict[str, Path], key: str, default: int
) -> None:
    assert CONFIG_KEYS[key].type_ is int
    assert get_positive_int_config(key) == default
    set_config(key, "5")
    assert get_positive_int_config(key) == 5


@pytest.mark.parametrize("key", [BENCHMARK_QUALIFICATION_REPEATS_KEY, BENCHMARK_PLANNED_SAMPLES_KEY])
def test_zero_count_is_rejected(patch_config_paths: dict[str, Path], key: str) -> None:
    set_config(key, "0")
    with pytest.raises(ValueError, match=key):
        get_positive_int_config(key)


def test_recall_fetch_timeout_default(patch_config_paths: dict[str, Path]) -> None:
    key = CONFIG_KEYS[BENCHMARK_RECALL_FETCH_TIMEOUT_KEY]
    assert key.name == "benchmark.recall_fetch_timeout_s"
    assert key.type_ is int
    assert key.default == 120
    assert get_positive_int_config(BENCHMARK_RECALL_FETCH_TIMEOUT_KEY) == 120
