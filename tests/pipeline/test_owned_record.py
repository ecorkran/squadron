"""The part that run records and review records share (slice 484)."""

from __future__ import annotations

import json
import os
import shutil
import socket
from pathlib import Path

from squadron.pipeline.owned_record import RUNNING_STATUS, OwnedRecord, RecordKind, RunOwner
from squadron.pipeline.state import RunState, StateManager

#: Written by the version before the shared part moved out of ``RunState``.
BEFORE = Path(__file__).parent / "fixtures" / "state" / "v5_running_before_owned_record.json"


def test_an_older_state_file_loads_with_every_value(tmp_path: Path) -> None:
    written = json.loads(BEFORE.read_text())
    run_id = written["run_id"]
    shutil.copy(BEFORE, tmp_path / f"{run_id}.json")

    state = StateManager(tmp_path).load(run_id)

    assert isinstance(state, RunState) and isinstance(state, OwnedRecord)
    assert state.owner is not None and state.owner.pid == 4242
    assert state.model_dump(mode="json") == written


def test_a_new_state_file_has_the_same_keys(tmp_path: Path) -> None:
    manager = StateManager(tmp_path)
    run_id = manager.init_run("slice", {}, owner=RunOwner.current(30))
    saved = json.loads((tmp_path / f"{run_id}.json").read_text())
    before = json.loads(BEFORE.read_text())
    assert set(saved) == set(before)
    assert set(saved["owner"]) == set(before["owner"])
    assert saved["status"] == RUNNING_STATUS


def test_the_current_owner_is_this_process() -> None:
    owner = RunOwner.current(7)
    assert (owner.pid, owner.hostname) == (os.getpid(), socket.gethostname())
    assert owner.heartbeat_interval_s == 7


def test_the_kinds() -> None:
    assert [kind.value for kind in RecordKind] == ["run", "review"]
