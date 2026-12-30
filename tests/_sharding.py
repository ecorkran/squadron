"""Split the suite over several machines: ``pytest --shard 1/2`` runs one half, ``2/2`` the other.

A test's share follows from its id alone, so every machine, and every worker on it, works out the
same split without talking to the others.
"""

from __future__ import annotations

import re
import zlib
from typing import NamedTuple


class Shard(NamedTuple):
    """One share of the suite; ``index`` counts from 1."""

    index: int
    count: int

    def takes(self, node_id: str) -> bool:
        # Not hash(): Python seeds that differently in each process.
        return zlib.crc32(node_id.encode()) % self.count == self.index - 1


def parse_shard(text: str) -> Shard:
    """The shard ``INDEX/COUNT`` names; raises ``ValueError`` for one that does not exist."""
    match = re.fullmatch(r"(\d+)/(\d+)", text.strip())
    if match is None or not 1 <= int(match[1]) <= int(match[2]):
        raise ValueError(f"--shard needs INDEX/COUNT with 1 <= INDEX <= COUNT, got {text!r}")
    return Shard(int(match[1]), int(match[2]))
