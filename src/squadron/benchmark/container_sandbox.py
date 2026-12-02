"""The container sandbox: a case's published image runs its environment (slice 429 D5).

The producer works on the host, on a history-free copy of the image's repository, in the
scrubbed environment as for every other kind. The repository's own interpreter and packages
are in a container with no network, reached only through the testbed relay (D11). Entering
runs D5's steps in order and a failure at any of them removes the container, the staging
directory, the tree, the home, the output directory and the lock, in that order, so no copy
of the image's later history outlives a failed enter.
"""

from __future__ import annotations

import logging
import shlex
import shutil
import stat
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from types import TracebackType
from typing import Any, Self

from squadron.benchmark import public_harness
from squadron.benchmark.confinement import confine_producer
from squadron.benchmark.container_instructions import (
    INSTRUCTION_FILE_NAMES,
    write_instruction_files,
)
from squadron.benchmark.container_stage import (
    copy_missing_files,
    environment_identity,
    require_mode_only,
)
from squadron.benchmark.sandbox import (
    CONTAINER_ROOT_LABEL,
    CONTAINER_SANDBOX_LABEL,
    OUT_SUFFIX,
    STAGE_SUFFIX,
    benchmark_root,
    producer_environment,
)
from squadron.benchmark.scrubbed_env import CredentialGrant, ScrubbedEnvironment
from squadron.benchmark.testbed_relay import TestbedRelay, exec_argv, wrapper_script
from squadron.core.process_runner import ProcessRunner
from squadron.metrology.benchmark_environment import EnvironmentIdentity
from squadron.providers.base import ProfileName
from squadron.replay.history_free_sandbox import (
    HistoryFreeSandbox,
    SandboxError,
    lock_path,
    remove_tree,
    run_checked,
    unlink_quietly,
    write_sandbox_lock,
)

_logger = logging.getLogger(__name__)

DOCKER = "docker"
GIT = "git"
RELAY_SOCKET_NAME = "testbed.sock"
KEEP_ALIVE_COMMAND = ("tail", "-f", "/dev/null")


class InstructionFileTracked(SandboxError):
    """The image's repository tracks a file the sandbox would overwrite with its instructions."""


class ContainerSandbox:
    """Context manager: stage, build and start one case's tree, container and relay."""

    def __init__(
        self,
        *,
        case_row: Mapping[str, Any],
        image_ref: str,
        sandbox_id: str,
        runner: ProcessRunner,
        harness_env: Mapping[str, str],
        install_timeout_s: float,
        suite_timeout_s: float,
        root: Path | None = None,
    ) -> None:
        self._base_commit = public_harness.base_commit(case_row)
        self._image_ref = image_ref
        self._sandbox_id = sandbox_id
        self._runner = runner
        self._harness_env = harness_env
        self._docker_timeout_s = install_timeout_s
        self._suite_timeout_s = suite_timeout_s
        self._root = root if root is not None else benchmark_root()
        self._tree = self._root / sandbox_id
        self._stage = self._root / f"{sandbox_id}{STAGE_SUFFIX}"
        self._out = self._root / f"{sandbox_id}{OUT_SUFFIX}"
        self._environment = ScrubbedEnvironment(
            self._root, sandbox_id, CredentialGrant.none(), harness_env
        )
        self._start_sha: str | None = None
        self._identity: EnvironmentIdentity | None = None
        self._relay: TestbedRelay | None = None
        self._kept = False

    @property
    def tree(self) -> Path:
        return self._tree

    @property
    def home(self) -> Path:
        return self._environment.home

    @property
    def output_dir(self) -> Path:
        return self._out

    @property
    def start_sha(self) -> str:
        if self._start_sha is None:
            raise RuntimeError("the sandbox has not been entered")
        return self._start_sha

    @property
    def identity(self) -> EnvironmentIdentity:
        if self._identity is None:
            raise RuntimeError("the sandbox has not been entered")
        return self._identity

    @property
    def _stage_container(self) -> str:
        return f"{self._sandbox_id}-stage"

    def keep(self) -> None:
        """Leave the tree, home, output directory and lock in place on exit."""
        self._kept = True

    def checkout_branch(self, name: str) -> None:
        """Put the tree on a new branch at the start commit; raises ``SandboxError``."""
        self._git(self._tree, "checkout", "-q", "-b", name)

    def container_output(self, command_text: str, timeout_s: float) -> str:
        """Run *command_text* in the container, environment active, and return its stdout."""
        argv = exec_argv(
            self._sandbox_id,
            public_harness.CONTAINER_WORKDIR,
            public_harness.ACTIVATION_COMMAND,
            command_text,
        )
        return run_checked(self._runner, *argv, timeout_s=timeout_s)

    def producer_env(self, profile: ProfileName, tools: Sequence[str] = ()) -> dict[str, str]:
        """The producer's environment: ``git``, ``uv`` and ``testbed`` on ``PATH``, no Docker."""
        environment = producer_environment(
            self._root, self._sandbox_id, profile, self._harness_env, tools
        )
        entry_points = [*(self.home / "bin").iterdir(), Path(sys.executable)]
        confine_producer(
            self.home,
            self._tree,
            Path(self._harness_env["HOME"]),
            entry_points,
            [self.home / RELAY_SOCKET_NAME],
        )
        return environment.variables(())

    def __enter__(self) -> Self:
        steps: list[tuple[str, Callable[[], None]]] = [
            ("lock", self._write_lock),
            ("stage the image's repository", self._stage_repository),
            ("check the staged HEAD against the base commit", self._check_head),
            ("build the history-free tree", self._build_tree),
            ("copy the build files and remove the stage", self._copy_build_files),
            ("check the tree is clean", self._check_clean),
            ("start the container", self._start_container),
            ("write the instructions, wrapper and relay", self._write_and_relay),
            ("read the environment identity", self._read_identity),
        ]
        step = steps[0][0]
        built = False
        try:
            for name, action in steps:
                step = name
                action()
            built = True
        except SandboxError:
            _logger.exception("container sandbox %s: %s failed", self._sandbox_id, step)
            raise
        except OSError as exc:
            _logger.exception("container sandbox %s: %s failed", self._sandbox_id, step)
            raise SandboxError(f"{step}: {exc}") from exc
        finally:
            if not built:
                self._cleanup_after_failure()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        if self._relay is not None:
            self._relay.__exit__(None, None, None)
            self._relay = None
        if not self._remove_containers():
            return  # the tree and lock stay, for the sweep that also removes the container
        if not self._kept:
            self._remove_files()

    def _write_lock(self) -> None:
        self._root.mkdir(parents=True, exist_ok=True)
        write_sandbox_lock(self._runner, self._root, self._sandbox_id)

    def _docker(self, *argv: str) -> str:
        return run_checked(self._runner, DOCKER, *argv, timeout_s=self._docker_timeout_s)

    def _git(self, repository: Path, *argv: str) -> str:
        return run_checked(self._runner, GIT, "-C", str(repository), *argv)

    def _labels(self) -> list[str]:
        return [
            "--label", f"{CONTAINER_ROOT_LABEL}={self._root}",
            "--label", f"{CONTAINER_SANDBOX_LABEL}={self._sandbox_id}",
        ]  # fmt: skip

    def _stage_repository(self) -> None:
        """Copy the image's working directory out of a created, never started container."""
        workdir = public_harness.CONTAINER_WORKDIR
        self._docker("create", "--name", self._stage_container, *self._labels(), self._image_ref)
        self._docker("cp", f"{self._stage_container}:{workdir}/.", str(self._stage))
        self._docker("rm", self._stage_container)

    def _check_head(self) -> None:
        """The staged HEAD may differ from the base commit in file modes only."""
        raw_diff = self._git(self._stage, "diff", "--raw", "--no-abbrev", self._base_commit, "HEAD")
        require_mode_only(raw_diff, self._base_commit)
        self._start_sha = self._git(self._stage, "rev-parse", "HEAD").strip()

    def _build_tree(self) -> None:
        history = HistoryFreeSandbox(
            start_sha=self.start_sha,
            sandbox_id=self._sandbox_id,
            repo_root=self._stage,
            runner=self._runner,
            root=self._root,
        )
        history.__enter__()  # rewrites the lock; a failed build removes tree and lock itself

    def _copy_build_files(self) -> None:
        """Copy the staged files the tree lacks (git ignores them), then remove the stage."""
        copy_missing_files(self._stage, self._tree)
        shutil.rmtree(self._stage)

    def _check_clean(self) -> None:
        tracked = self._git(self._tree, "ls-files", "--", *INSTRUCTION_FILE_NAMES).split()
        if tracked:
            raise InstructionFileTracked(
                f"the image's repository tracks {', '.join(tracked)}; the sandbox would overwrite it"
            )
        status = self._git(self._tree, "status", "--porcelain")
        if status.strip():
            raise SandboxError(f"the tree is not clean after the copy:\n{status.strip()}")
        self._environment.prepare()
        self._out.mkdir()

    def _start_container(self) -> None:
        workdir = public_harness.CONTAINER_WORKDIR
        self._docker(
            "run", "-d", "--network", "none", "--name", self._sandbox_id, *self._labels(),
            "-v", f"{self._tree}:{workdir}", "-w", workdir,
            self._image_ref, *KEEP_ALIVE_COMMAND,
        )  # fmt: skip

    def _write_and_relay(self) -> None:
        write_instruction_files(self._tree)
        socket_path = self.home / RELAY_SOCKET_NAME
        wrapper = self.home / "bin" / "testbed"
        wrapper.write_text(wrapper_script(socket_path, sys.executable))
        wrapper.chmod(wrapper.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        relay = TestbedRelay(
            self._runner,
            self._sandbox_id,
            self._tree,
            public_harness.CONTAINER_WORKDIR,
            public_harness.ACTIVATION_COMMAND,
            socket_path,
            self._suite_timeout_s,
        )
        relay.__enter__()
        self._relay = relay

    def _read_identity(self) -> None:
        """The image locks this environment: its id, the container's Python, Docker's version."""
        image = self._docker(
            "image", "inspect", "--format", "{{.Id}} {{.Os}}/{{.Architecture}}", self._image_ref
        ).split()
        # `container_output` activates the image environment, so `python` is its interpreter.
        python = self.container_output(
            shlex.join(["python", "-c", "import platform; print(platform.python_version())"]),
            self._docker_timeout_s,
        )
        docker_version = self._docker("version", "--format", "{{.Server.Version}}")
        self._identity = environment_identity(
            self._image_ref, image, python.strip(), docker_version.strip()
        )

    def _remove_containers(self) -> bool:
        """``docker rm -f`` both containers (either may not exist); False after a WARNING."""
        try:
            self._docker("rm", "-f", self._sandbox_id, self._stage_container)
        except SandboxError as exc:
            _logger.warning(
                "container sandbox %s: cannot remove its containers (tree and lock stay): %s",
                self._sandbox_id,
                exc,
            )
            return False
        return True

    def _remove_files(self) -> None:
        """Remove the stage, tree, home, output directory, then the lock. Never raises."""
        remove_tree(self._stage)
        remove_tree(self._tree)
        self._environment.cleanup()
        shutil.rmtree(self._out, ignore_errors=True)
        unlink_quietly(lock_path(self._root, self._sandbox_id))

    def _cleanup_after_failure(self) -> None:
        """Remove, in order, the container, the stage, the tree, home, out and the lock."""
        if self._relay is not None:
            self._relay.__exit__(None, None, None)
            self._relay = None
        if self._remove_containers():
            self._remove_files()
