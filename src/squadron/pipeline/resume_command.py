"""The command text that continues a run (slice 481 D3).

Imports nothing from squadron: ``executor.py`` needs it, and ``state.py`` imports
``executor.py``.
"""

from __future__ import annotations


def resume_command(run_id: str, argument: str | None = None) -> str:
    """``sq run --resume`` for *run_id*, followed by *argument* when one is given."""
    command = f"sq run --resume {run_id}"
    return command if argument is None else f"{command} {argument}"
