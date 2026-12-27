"""Command output without its terminal styling, which CI's forced colour adds."""

from __future__ import annotations

import re

_STYLE = re.compile(r"\x1b\[[0-9;?]*[a-zA-Z]")


def unstyle(text: str) -> str:
    return _STYLE.sub("", text)
