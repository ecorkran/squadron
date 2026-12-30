"""Splitting the suite over machines runs every test exactly once."""

from __future__ import annotations

import pytest

from tests._sharding import Shard, parse_shard


@pytest.mark.parametrize("count", [1, 2, 3])
def test_every_test_is_in_exactly_one_shard(count: int) -> None:
    shards = [Shard(index, count) for index in range(1, count + 1)]
    for number in range(500):
        node_id = f"tests/test_x.py::test_y[{number}-é]"
        assert sum(shard.takes(node_id) for shard in shards) == 1


def test_a_split_does_not_change_between_processes() -> None:
    assert Shard(1, 2).takes("tests/test_x.py::test_a") is True
    assert Shard(2, 2).takes("tests/test_x.py::test_a") is False


def test_the_option_is_index_and_count() -> None:
    assert parse_shard("2/3") == Shard(2, 3)


@pytest.mark.parametrize("text", ["0/2", "3/2", "1", "", "a/b", "1/0"])
def test_a_shard_that_does_not_exist_is_refused(text: str) -> None:
    with pytest.raises(ValueError, match="--shard"):
        parse_shard(text)
