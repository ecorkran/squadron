"""Live proof of the container sandbox on the trial image (slice 429 Task 19, D5).

Needs a Docker daemon and the trial image (pulled if absent). Not in the default run:
``uv run pytest -m live_docker tests/benchmark/test_container_sandbox_live.py -v``.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import uuid
from collections.abc import Iterator
from pathlib import Path

import pytest

from squadron.benchmark import public_harness
from squadron.benchmark.container_sandbox import ContainerSandbox
from squadron.benchmark.sandbox import CONTAINER_ROOT_LABEL
from squadron.core.process_runner import SubprocessRunner
from tests._hermetic import REAL_HOME  # the conftest swaps HOME for every test
from tests.benchmark.public_support import public_row
from tests.benchmark.test_testbed_relay_live import docker, ensure_image

pytestmark = pytest.mark.live_docker

DOCKER_TIMEOUT_S = 600
SUITE_TIMEOUT_S = 300
#: A connection attempt to a routable address; a ``--network none`` container has no route.
CONNECT_PROBE = "import socket; socket.create_connection(('1.1.1.1', 80), timeout=5)"


@pytest.fixture
def root() -> Iterator[Path]:
    if shutil.which("docker") is None or docker("info").returncode != 0:
        pytest.skip("no Docker daemon")
    # Under /tmp so the relay's socket path fits the platform limit.
    path = Path(tempfile.mkdtemp(dir="/tmp", prefix="sq429-sbx-")).resolve()
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


def labelled_containers(root: Path) -> list[str]:
    listed = docker("ps", "-a", "-q", "--filter", f"label={CONTAINER_ROOT_LABEL}={root}")
    assert listed.returncode == 0, listed.stderr
    return listed.stdout.split()


def run_testbed(sandbox: ContainerSandbox, *argv: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(sandbox.home / "bin" / "testbed"), *argv],
        cwd=sandbox.tree,
        capture_output=True,
        text=True,
        timeout=SUITE_TIMEOUT_S,
    )


def test_a_real_sandbox_runs_commands_in_the_container_and_leaves_nothing(root: Path) -> None:
    row = public_row()
    image = public_harness.image_reference(row)
    ensure_image(image)
    sandbox = ContainerSandbox(
        case_row=row,
        image_ref=image,
        sandbox_id=f"sq429-{uuid.uuid4().hex[:8]}",
        runner=SubprocessRunner(),
        harness_env={**os.environ, "HOME": str(REAL_HOME)},
        install_timeout_s=DOCKER_TIMEOUT_S,
        suite_timeout_s=SUITE_TIMEOUT_S,
        root=root,
    )
    with sandbox:
        assert len(labelled_containers(root)) == 1
        printed = run_testbed(sandbox, "python", "-c", "print(1)")
        assert printed.returncode == 0, printed.stderr
        assert printed.stdout.strip() == "1"
        connected = run_testbed(sandbox, "python", "-c", CONNECT_PROBE)
        assert connected.returncode != 0
    assert labelled_containers(root) == []
    assert sorted(path.name for path in root.iterdir()) == []
