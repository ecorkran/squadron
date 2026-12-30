"""The executor's progress interface (slice 174 D12).

``execute_pipeline`` reports step starts, ``each`` item starts and step
completions to one ``RunObserver``. ``RunStateRecorder`` is the
``StateManager``-backed implementation that records them in the run's state
file. This is internal bookkeeping, separate from the user-bindable events
dispatcher (``squadron.events``): it always runs, is synchronous, and never
fails a step through a progress write.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from squadron.pipeline.executor import StepResult
    from squadron.pipeline.models import ActionResult
    from squadron.pipeline.state import ActiveItem, RunState, StateManager


class RunObserver(Protocol):
    """Receives the executor's progress notifications, on the event-loop thread."""

    def step_started(self, step_name: str) -> None: ...

    def item_started(self, step_name: str, item: ActiveItem) -> None: ...

    def step_completed(self, result: StepResult) -> None: ...

    def round_completed(self, step_name: str, iteration: int, results: list[ActionResult]) -> None: ...


class RunStateRecorder:
    """Records a run's progress in its state file through ``StateManager``."""

    def __init__(
        self,
        state_mgr: StateManager,
        run_id: str,
        has_pause_command: Callable[[RunState], bool] | None = None,
    ) -> None:
        self._state_mgr = state_mgr
        self._run_id = run_id
        self._has_pause_command = has_pause_command

    def step_started(self, step_name: str) -> None:
        """Record the running step; clears the active item."""
        self._state_mgr.record_step_started(self._run_id, step_name)

    def item_started(self, step_name: str, item: ActiveItem) -> None:
        """Record the running ``each`` item."""
        self._state_mgr.record_item_started(self._run_id, item)

    def step_completed(self, result: StepResult) -> None:
        """Append the step and record any compact summaries it produced."""
        self._state_mgr.record_step_completed(self._run_id, result, self._has_pause_command)

    def round_completed(self, step_name: str, iteration: int, results: list[ActionResult]) -> None:
        """Nothing to record: the loop's final StepResult is what the state file keeps."""
