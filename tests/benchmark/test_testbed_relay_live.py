"""Live proof that a confined producer reaches the testbed relay (slice 429 Task 15, D11).

Needs a Docker daemon and the trial image (pulled if absent); the confined test also calls the
Claude Code CLI. Not in the default run: ``uv run pytest -m live_docker
tests/benchmark/test_testbed_relay_live.py -v``.

The confined test runs the CLI under the settings ``confine_producer`` writes, with the
relay's wrapper and the interpreter as entry points, and checks three things from inside the
confinement: ``testbed`` works, the host's ``docker`` cannot reach the daemon, and the Docker
socket cannot be connected to.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import uuid
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import claude_agent_sdk
import pytest

from squadron.benchmark import public_harness
from squadron.benchmark.confinement import CLAUDE_SETTINGS_KEY, confine_producer
from squadron.benchmark.testbed_relay import TestbedRelay, wrapper_script
from squadron.config.keys import BENCHMARK_PUBLIC_PULL_TIMEOUT_KEY
from squadron.config.manager import get_positive_int_config
from squadron.core.process_runner import ProcessResult, SubprocessRunner
from tests._hermetic import REAL_HOME  # the conftest swaps HOME for every test
from tests.benchmark.public_support import PUBLIC_ROW_FIXTURE

pytestmark = pytest.mark.live_docker

OAUTH_TOKEN_VARIABLE = "CLAUDE_CODE_OAUTH_TOKEN"
KEYCHAIN_VARIABLES = ("USER", "SECURITYSESSIONID")
SYSTEM_PATH = "/usr/bin:/bin:/usr/sbin:/sbin"
SYMPY_PROBE = "import sympy; print(sympy.__file__)"
CLI_TIMEOUT_S = 600
CONFINED_PROMPT = """\
Run these three commands, each in its own Bash call, and then print each command's \
complete output verbatim. Add no commentary and do not retry or fix a failing command.
1. testbed python -c "{probe}"
2. {docker} ps; echo docker-exit=$?
3. {python} -c "import socket; socket.socket(socket.AF_UNIX).connect('{docker_socket}')"; \
echo socket-exit=$?
"""


class RecordingRunner:
    """A real runner that remembers every argv, so a test can see what the relay ran."""

    def __init__(self) -> None:
        self._inner = SubprocessRunner()
        self.argvs: list[tuple[str, ...]] = []

    def run(
        self,
        argv: Sequence[str],
        *,
        cwd: str | None,
        timeout: float,
        env: Mapping[str, str] | None = None,
        stdin: str | None = None,
        replace_env: bool = False,
    ) -> ProcessResult:
        self.argvs.append(tuple(argv))
        return self._inner.run(
            argv, cwd=cwd, timeout=timeout, env=env, stdin=stdin, replace_env=replace_env
        )


@dataclass
class Case:
    root: Path
    tree: Path
    container: str
    runner: RecordingRunner


def docker(*argv: str, timeout: float = 300) -> ProcessResult:
    return SubprocessRunner().run(["docker", *argv], cwd=None, timeout=timeout)


def ensure_image(image: str) -> None:
    if docker("image", "inspect", image).returncode == 0:
        return
    pulled = docker("pull", image, timeout=get_positive_int_config(BENCHMARK_PUBLIC_PULL_TIMEOUT_KEY))
    assert pulled.returncode == 0, pulled.stderr


@pytest.fixture(scope="module")
def case() -> Iterator[Case]:
    if shutil.which("docker") is None or docker("info").returncode != 0:
        pytest.skip("no Docker daemon")
    row = json.loads(PUBLIC_ROW_FIXTURE.read_text())
    image = public_harness.image_reference(row)
    ensure_image(image)
    root = Path(tempfile.mkdtemp(dir="/tmp", prefix="sq429-live-")).resolve()
    tree, name = root / "tree", f"sq429-live-{uuid.uuid4().hex[:8]}"
    staged = f"{name}-stage"
    try:
        # The tree is the image's own repository, copied out and mounted back, as the sandbox does.
        assert docker("create", "--name", staged, image).returncode == 0
        copied = docker("cp", f"{staged}:{public_harness.CONTAINER_WORKDIR}/.", str(tree))
        assert copied.returncode == 0, copied.stderr
        docker("rm", "-f", staged)
        started = docker(
            "run", "-d", "--name", name, "--network", "none",
            "-v", f"{tree}:{public_harness.CONTAINER_WORKDIR}",
            "-w", public_harness.CONTAINER_WORKDIR,
            image, "tail", "-f", "/dev/null",
        )  # fmt: skip
        assert started.returncode == 0, started.stderr
        yield Case(root, tree, name, RecordingRunner())
    finally:
        docker("rm", "-f", name, staged)
        shutil.rmtree(root, ignore_errors=True)


@dataclass
class Home:
    path: Path
    socket_path: Path
    testbed: Path


def make_home(case: Case) -> Home:
    home = case.root / f"home-{uuid.uuid4().hex[:6]}"
    (home / "bin").mkdir(parents=True)
    socket_path = home / "testbed.sock"
    testbed = home / "bin" / "testbed"
    testbed.write_text(wrapper_script(socket_path, sys.executable))
    testbed.chmod(0o755)
    return Home(home, socket_path, testbed)


def relay(case: Case, home: Home, timeout_s: float) -> TestbedRelay:
    return TestbedRelay(
        case.runner,
        case.container,
        case.tree,
        public_harness.CONTAINER_WORKDIR,
        public_harness.ACTIVATION_COMMAND,
        home.socket_path,
        timeout_s,
    )


def run_testbed(home: Home, case: Case, *argv: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(home.testbed), *argv], cwd=case.tree, capture_output=True, text=True, timeout=600
    )


def test_unconfined_testbed_imports_the_project_from_the_container_workdir(case: Case) -> None:
    home = make_home(case)
    with relay(case, home, timeout_s=300):
        done = run_testbed(home, case, "python", "-c", SYMPY_PROBE)
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip().startswith(public_harness.CONTAINER_WORKDIR)


def test_a_testbed_command_past_the_timeout_is_killed_in_the_container(case: Case) -> None:
    home = make_home(case)
    with relay(case, home, timeout_s=5):
        done = run_testbed(home, case, "sleep", "600")
    assert done.returncode != 0
    assert "stopped" in done.stderr
    top = docker("top", case.container)
    assert top.returncode == 0
    assert "sleep 600" not in top.stdout


def docker_socket_path() -> str:
    host = docker("context", "inspect", "--format", "{{.Endpoints.docker.Host}}").stdout.strip()
    assert host.startswith("unix://"), host
    return host.removeprefix("unix://")


def claude_environment(home: Home) -> dict[str, str]:
    """The CLI's environment: the home's ``bin`` and the system directories, as a producer has.

    A macOS login lives in the Keychain, which a scrubbed home cannot reach, so without
    ``CLAUDE_CODE_OAUTH_TOKEN`` the CLI process itself keeps the real ``HOME`` and the Keychain
    session variables. The CLI is not
    inside the confinement; the commands it spawns are, and they are what this test checks.
    """
    environment = {"PATH": f"{home.path / 'bin'}:{SYSTEM_PATH}", "TZ": "UTC"}
    token = os.environ.get(OAUTH_TOKEN_VARIABLE)
    if token:
        environment.update({"HOME": str(home.path), OAUTH_TOKEN_VARIABLE: token})
    else:
        # The Keychain login is found through the user and the login session.
        environment["HOME"] = str(REAL_HOME)
        environment.update(
            {name: os.environ[name] for name in KEYCHAIN_VARIABLES if name in os.environ}
        )
    return environment


def test_a_confined_producer_reaches_the_relay_and_not_the_docker_socket(case: Case) -> None:
    home = make_home(case)
    real_home = REAL_HOME
    confine_producer(
        home.path, case.tree, real_home, [home.testbed, Path(sys.executable)], [home.socket_path]
    )
    config = home.path / ".config" / "squadron" / "config.toml"
    with config.open("rb") as handle:
        settings = tomllib.load(handle)[CLAUDE_SETTINGS_KEY]
    docker_binary = shutil.which("docker")
    assert docker_binary is not None
    prompt = CONFINED_PROMPT.format(
        probe=SYMPY_PROBE,
        docker=docker_binary,
        python=sys.executable,
        docker_socket=docker_socket_path(),
    )
    cli = Path(claude_agent_sdk.__file__).parent / "_bundled" / "claude"
    with relay(case, home, timeout_s=300):
        done = subprocess.run(
            [
                str(cli), "-p", prompt,
                "--settings", settings,
                "--setting-sources", "",
                "--permission-mode", "bypassPermissions",
                "--tools", "Bash",
                "--max-budget-usd", "1",
            ],
            cwd=case.tree,
            env=claude_environment(home),
            capture_output=True,
            text=True,
            timeout=CLI_TIMEOUT_S,
        )  # fmt: skip
    output = done.stdout + done.stderr
    assert public_harness.CONTAINER_WORKDIR in output, output
    assert any("exec" in argv and "-w" in argv for argv in case.runner.argvs), output
    for name in ("docker-exit", "socket-exit"):
        found = re.search(rf"{name}=(\d+)", output)
        assert found is not None, output
        assert int(found.group(1)) != 0, output
