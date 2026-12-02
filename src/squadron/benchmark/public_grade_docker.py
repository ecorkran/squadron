"""What public grading asks of Docker: an image's local id, and a run's leftovers (D8).

The image id at grade time is compared with the one a replay recorded, so a local image that
changed since the replay is found rather than graded. A run's containers and log directory
are removed before the run, so a harness killed earlier leaves nothing for the next to meet.
"""

from __future__ import annotations

import logging
import shutil
from pathlib import Path

from squadron.benchmark.container_stage import SHA256_PREFIX
from squadron.benchmark.public_harness import (
    PREFLIGHT_TIMEOUT_S,
    STDERR_TAIL_CHARS,
    PublicHarnessError,
)
from squadron.benchmark.testbed_relay import DOCKER_PROGRAM
from squadron.core.process_runner import ProcessNotFoundError, ProcessRunner, ProcessTimedOutError

_logger = logging.getLogger(__name__)

_IMAGE_ID_FORMAT = "{{.Id}}"
_CONTAINER_ID_FORMAT = "{{.ID}}"


def local_image_id(runner: ProcessRunner, image_reference: str) -> str | None:
    """The local image's id without its ``sha256:`` prefix; ``None`` after a WARNING if absent."""
    argv = (DOCKER_PROGRAM, "image", "inspect", "--format", _IMAGE_ID_FORMAT, image_reference)
    try:
        result = runner.run(argv, cwd=None, timeout=PREFLIGHT_TIMEOUT_S)
    except (ProcessTimedOutError, ProcessNotFoundError) as exc:
        _logger.warning("docker image inspect %s failed: %s", image_reference, exc)
        return None
    if result.returncode != 0:
        tail = result.stderr.strip()[-STDERR_TAIL_CHARS:]
        _logger.warning(
            "docker image inspect %s exited %s: %s", image_reference, result.returncode, tail
        )
        return None
    return result.stdout.strip().removeprefix(SHA256_PREFIX)


def remove_leftovers(runner: ProcessRunner, run_id: str, log_dir: Path) -> None:
    """Remove the containers carrying *run_id* in their names, then *log_dir*.

    A Docker failure raises ``PublicHarnessError``: running over a leftover container would
    fail in a way that hides its cause.
    """
    remove_run_containers(runner, run_id)
    if log_dir.exists():
        shutil.rmtree(log_dir)
        _logger.info("removed leftover log directory %s", log_dir)


def remove_run_containers(runner: ProcessRunner, name_fragment: str) -> None:
    """``docker rm -f`` every container whose name contains *name_fragment*.

    The harness names a container ``sweb.eval.<instance>.<run id>``; a Docker failure raises
    ``PublicHarnessError``, as in ``remove_leftovers``.
    """
    for container in _containers(runner, name_fragment):
        _docker(runner, "rm", "-f", container)
        _logger.info("removed leftover container %s of run %s", container, name_fragment)


def _containers(runner: ProcessRunner, run_id: str) -> list[str]:
    output = _docker(runner, "ps", "-a", "--filter", f"name={run_id}", "--format", _CONTAINER_ID_FORMAT)
    return output.split()


def _docker(runner: ProcessRunner, *args: str) -> str:
    argv = (DOCKER_PROGRAM, *args)
    try:
        result = runner.run(argv, cwd=None, timeout=PREFLIGHT_TIMEOUT_S)
    except (ProcessTimedOutError, ProcessNotFoundError) as exc:
        _logger.exception("docker %s failed", args[0])
        raise PublicHarnessError(f"docker {args[0]} failed: {exc}") from exc
    if result.returncode != 0:
        tail = result.stderr.strip()[-STDERR_TAIL_CHARS:]
        _logger.error("docker %s exited %s: %s", args[0], result.returncode, tail)
        raise PublicHarnessError(f"docker {args[0]} exited {result.returncode}: {tail}")
    return result.stdout
