"""The orphan sweep's stage directories and container removal (slice 429 D5, State Management)."""

from __future__ import annotations

import logging
import subprocess
from pathlib import Path

import pytest

from squadron.benchmark.sandbox import (
    CONTAINER_ROOT_LABEL,
    CONTAINER_SANDBOX_LABEL,
    STAGE_SUFFIX,
    sweep_benchmark_orphans,
)
from squadron.core.process_lock import ProcessLock, current_process_lock
from squadron.core.process_runner import SubprocessRunner
from tests.benchmark.public_support import (
    DockerScript,
    docker_failed,
    docker_missing,
    docker_ok,
)


def dead_pid() -> int:
    done = subprocess.Popen(["true"])
    done.wait()
    return done.pid


def plant_lock(root: Path, name: str, lock: ProcessLock | None) -> None:
    root.mkdir(parents=True, exist_ok=True)
    if lock is not None:
        (root / f"{name}.lock").write_text(lock.to_json())


def listing(*pairs: tuple[str, str]) -> str:
    return "".join(f"{name}\t{sandbox_id}\n" for name, sandbox_id in pairs)


def removed(docker: DockerScript) -> list[str]:
    return [call.argv[-1] for call in docker.calls_to("rm")]


def test_a_live_sandboxs_stage_is_left_alone_by_another_sweep(tmp_path: Path) -> None:
    root = tmp_path / "root"
    live = current_process_lock(SubprocessRunner())
    (root / f"alive{STAGE_SUFFIX}").mkdir(parents=True)
    plant_lock(root, "alive", live)
    sweep_benchmark_orphans(SubprocessRunner(), root)
    assert (root / f"alive{STAGE_SUFFIX}").is_dir()


def test_a_dead_sandboxs_stage_is_removed_with_its_lock(tmp_path: Path) -> None:
    root = tmp_path / "root"
    live = current_process_lock(SubprocessRunner())
    for name in ("dead", f"dead{STAGE_SUFFIX}"):
        (root / name).mkdir(parents=True)
    plant_lock(root, "dead", ProcessLock(pid=dead_pid(), started_at=live.started_at))
    sweep_benchmark_orphans(SubprocessRunner(), root)
    assert sorted(path.name for path in root.iterdir()) == []


def test_a_stage_whose_tree_is_missing_is_judged_by_the_lock(tmp_path: Path) -> None:
    root = tmp_path / "root"
    live = current_process_lock(SubprocessRunner())
    for name in ("gone", "kept"):
        (root / f"{name}{STAGE_SUFFIX}").mkdir(parents=True)
    plant_lock(root, "gone", ProcessLock(pid=dead_pid(), started_at=live.started_at))
    plant_lock(root, "kept", live)
    sweep_benchmark_orphans(SubprocessRunner(), root)
    assert sorted(path.name for path in root.iterdir()) == ["kept.lock", "kept.stage"]


def test_a_labelled_container_with_no_directory_and_no_lock_is_removed(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    root = tmp_path / "root"
    root.mkdir()
    docker = DockerScript()
    docker.script("ps", docker_ok(stdout=listing(("sandbox-x", "x"), ("sandbox-x-stage", "x"))))
    docker.script("rm", docker_ok())
    with caplog.at_level(logging.WARNING):
        sweep_benchmark_orphans(docker, root, containers=True)
    assert removed(docker) == ["sandbox-x", "sandbox-x-stage"]
    assert "removing orphaned benchmark container sandbox-x" in caplog.text


def test_a_container_with_a_live_lock_stays(tmp_path: Path) -> None:
    root = tmp_path / "root"
    plant_lock(root, "alive", current_process_lock(SubprocessRunner()))
    docker = DockerScript()
    docker.script("ps", docker_ok(stdout=listing(("sandbox-alive", "alive"))))
    sweep_benchmark_orphans(docker, root, containers=True)
    assert docker.calls_to("rm") == []


def test_the_listing_names_only_this_roots_label(tmp_path: Path) -> None:
    root = tmp_path / "root"
    root.mkdir()
    docker = DockerScript().script("ps", docker_ok())
    sweep_benchmark_orphans(docker, root, containers=True)
    (call,) = docker.calls_to("ps")
    assert ["--filter", f"label={CONTAINER_ROOT_LABEL}={root}"] == list(call.argv[3:5])
    assert CONTAINER_SANDBOX_LABEL in call.argv[-1]


def test_without_containers_no_docker_call_is_made(tmp_path: Path) -> None:
    root = tmp_path / "root"
    root.mkdir()
    docker = DockerScript()
    sweep_benchmark_orphans(docker, root)
    assert docker.calls == []


def test_a_missing_docker_sweeps_the_directories_and_warns(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    root = tmp_path / "root"
    live = current_process_lock(SubprocessRunner())
    (root / "dead").mkdir(parents=True)
    plant_lock(root, "dead", ProcessLock(pid=dead_pid(), started_at=live.started_at))
    docker = DockerScript().script("ps", docker_missing())
    with caplog.at_level(logging.WARNING):
        sweep_benchmark_orphans(docker, root, containers=True)
    assert not (root / "dead").exists()
    assert "could not list benchmark containers" in caplog.text


def test_a_failed_listing_warns_and_sweeps_the_directories(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    root = tmp_path / "root"
    live = current_process_lock(SubprocessRunner())
    (root / "dead").mkdir(parents=True)
    plant_lock(root, "dead", ProcessLock(pid=dead_pid(), started_at=live.started_at))
    docker = DockerScript().script("ps", docker_failed(stderr="daemon down"))
    with caplog.at_level(logging.WARNING):
        sweep_benchmark_orphans(docker, root, containers=True)
    assert not (root / "dead").exists()
    assert "daemon down" in caplog.text


def test_a_failed_removal_warns_and_the_sweep_goes_on(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    root = tmp_path / "root"
    root.mkdir()
    docker = DockerScript()
    docker.script("ps", docker_ok(stdout=listing(("one", "x"), ("two", "y"))))
    docker.script("rm", docker_failed(stderr="busy"), docker_ok())
    with caplog.at_level(logging.WARNING):
        sweep_benchmark_orphans(docker, root, containers=True)
    assert removed(docker) == ["one", "two"]
    assert "could not remove benchmark container one: busy" in caplog.text
