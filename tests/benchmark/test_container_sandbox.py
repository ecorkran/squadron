"""The container sandbox's enter, identity, producer environment and exit (slice 429 D5).

``DockerScript`` answers every docker call. Its ``cp`` copies a fixture "image" repository,
a real git repository checked out at ``HEAD`` with a later commit and tags beyond it and an
ignored build directory, so git runs for real. Roots live under ``/tmp`` because the relay's
socket path must fit the platform limit.
"""

from __future__ import annotations

import json
import logging
import os
import shutil
import sys
import tempfile
import tomllib
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

import pytest

from squadron.benchmark import container_sandbox, container_stage
from squadron.benchmark.case_runners import PRODUCER_BRANCH
from squadron.benchmark.confinement import CLAUDE_SETTINGS_KEY
from squadron.benchmark.container_sandbox import ContainerSandbox, InstructionFileTracked
from squadron.benchmark.sandbox import CONTAINER_ROOT_LABEL, CONTAINER_SANDBOX_LABEL
from squadron.benchmark.scrubbed_env import SYSTEM_PATH_DIRS
from squadron.core.process_runner import ProcessResult
from squadron.providers.base import ProfileName
from squadron.replay.history_free_sandbox import SandboxError
from squadron.review.persistence import REVIEWS_DIR
from tests.benchmark.public_support import (
    Call,
    DockerScript,
    docker_failed,
    docker_missing,
    docker_ok,
    docker_timeout,
    public_row,
)
from tests.conftest import run_test_git

IMAGE = "registry.example/case-image:latest"
SANDBOX_ID = "sbx-1"
BUILD_FILE = "build/lib.so"
LOGO = "logo.png"
IMAGE_ID = "sha256:" + "ab" * 32


def git(path: Path, *args: str) -> str:
    return run_test_git(path, *args).strip()


@dataclass
class Image:
    """A fixture image: its repository directory and the commits that matter."""

    repo: Path
    base: str
    head: str


def build_image(
    parent: Path,
    *,
    content_change: bool = False,
    binary_change: bool = False,
    case_clash: bool = False,
) -> Image:
    repo = parent / "image-testbed"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    (repo / ".gitignore").write_text("build/\n")
    (repo / "app.py").write_text("print('a')\n")
    # A binary file that changes mode only: numstat reports it as "-  -", like a real change.
    (repo / LOGO).write_bytes(b"\x89PNG\x00\x01\x02")
    git(repo, "add", "-A")
    if case_clash:
        # Two paths that differ only in case, with different content, so a file system that
        # folds case can hold only one of them and the other shows as modified.
        for name, source in (("Readme.md", ".gitignore"), ("README.md", "app.py")):
            blob = git(repo, "hash-object", "-w", source)
            git(repo, "update-index", "--add", "--cacheinfo", f"100644,{blob},{name}")
    git(repo, "commit", "-q", "-m", "base")
    base = git(repo, "rev-parse", "HEAD")
    (repo / "app.py").chmod(0o755)
    (repo / LOGO).chmod(0o755)
    if content_change:
        (repo / "app.py").write_text("print('changed')\n")
    if binary_change:
        (repo / LOGO).write_bytes(b"\x89PNG\x00\x09")
    git(repo, "add", "app.py", LOGO)  # not -a: a clash file has no working-tree copy to stage
    git(repo, "commit", "-q", "-m", "image head")
    head = git(repo, "rev-parse", "HEAD")
    git(repo, "tag", "v1")
    (repo / "later.txt").write_text("later\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "later")
    git(repo, "tag", "v2")
    git(repo, "checkout", "-q", "--detach", head)
    (repo / "build").mkdir()
    (repo / BUILD_FILE).write_text("compiled\n")
    return Image(repo, base, head)


@dataclass
class World:
    root: Path
    real_home: Path
    image: Image
    docker: DockerScript
    lock_seen_on_create: list[bool] = field(default_factory=list)

    def sandbox(self, id_: str = SANDBOX_ID, root: Path | None = None) -> ContainerSandbox:
        return ContainerSandbox(
            case_row=public_row(base_commit=self.image.base),
            image_ref=IMAGE,
            sandbox_id=id_,
            runner=self.docker,
            harness_env={**os.environ, "HOME": str(self.real_home)},
            install_timeout_s=7,
            suite_timeout_s=11,
            root=root or self.root,
        )

    def leftovers(self, root: Path | None = None) -> list[str]:
        return sorted(p.name for p in (root or self.root).iterdir())

    def calls(self, subcommand: str) -> list[Call]:
        return self.docker.calls_to(subcommand)


def make_world(parent: Path, image: Image) -> World:
    root = parent / "root"
    real_home = parent / "real-home"
    real_home.mkdir()
    world = World(root, real_home, image, DockerScript())

    def create(call: Call) -> ProcessResult:
        world.lock_seen_on_create.append((root / f"{SANDBOX_ID}.lock").is_file())
        return docker_ok(call.argv, "container-id\n")

    def copy_out(call: Call) -> ProcessResult:
        shutil.copytree(image.repo, call.argv[3], symlinks=True)
        return docker_ok(call.argv)

    world.docker.script("create", create).script("cp", copy_out)
    world.docker.script("rm", docker_ok()).script("run", docker_ok(stdout="running\n"))
    world.docker.script("image inspect", docker_ok(stdout=f"{IMAGE_ID} linux/amd64\n"))
    world.docker.script("version", docker_ok(stdout="28.1.1\n"))
    world.docker.script("exec", docker_ok(stdout="3.9.19\n"))
    return world


@pytest.fixture
def parent() -> Iterator[Path]:
    path = Path(tempfile.mkdtemp(dir="/tmp", prefix="cs-")).resolve()
    yield path
    shutil.rmtree(path, ignore_errors=True)


@pytest.fixture
def world(parent: Path) -> World:
    return make_world(parent, build_image(parent))


def test_the_tree_has_one_commit_no_tags_and_the_ignored_build_files(world: World) -> None:
    with world.sandbox() as sandbox:
        assert git(sandbox.tree, "rev-list", "--count", "HEAD") == "1"
        assert git(sandbox.tree, "tag") == ""
        assert git(sandbox.tree, "status", "--porcelain") == ""
        assert (sandbox.tree / BUILD_FILE).read_text() == "compiled\n"
        assert sandbox.start_sha == world.image.head
        assert not (world.root / f"{SANDBOX_ID}.stage").exists()


def test_a_mode_only_change_of_a_binary_file_is_accepted(world: World) -> None:
    with world.sandbox() as sandbox:
        assert sandbox.start_sha == world.image.head
        assert git(sandbox.tree, "status", "--porcelain") == ""


def test_a_content_change_of_a_binary_file_is_refused(parent: Path) -> None:
    image_parent = parent / "variant"
    image_parent.mkdir()
    variant = make_world(image_parent, build_image(image_parent, binary_change=True))
    with pytest.raises(SandboxError, match=r"logo\.png"):
        with variant.sandbox():
            pytest.fail("must not enter")
    assert variant.leftovers() == []


def test_the_lock_exists_when_docker_create_runs(world: World) -> None:
    with world.sandbox():
        pass
    assert world.lock_seen_on_create == [True]


def test_a_content_change_in_the_image_head_is_refused_and_nothing_is_left(
    parent: Path, caplog: pytest.LogCaptureFixture
) -> None:
    image_parent = parent / "variant"
    image_parent.mkdir()
    variant = make_world(image_parent, build_image(image_parent, content_change=True))
    with caplog.at_level(logging.WARNING), pytest.raises(SandboxError, match=r"app\.py"):
        with variant.sandbox():
            pytest.fail("must not enter")
    assert variant.leftovers() == []
    assert variant.calls("rm"), "the created container is removed"
    assert any("check the staged HEAD" in r.message for r in caplog.records)


@pytest.mark.parametrize(
    ("subcommand", "outcome", "step"),
    [
        ("cp", docker_failed(code=1, stderr="no such path"), "stage the image's repository"),
        ("cp", docker_timeout(), "stage the image's repository"),
        ("run", docker_failed(code=125, stderr="name in use"), "start the container"),
        ("run", docker_timeout(), "start the container"),
    ],
)
def test_a_failing_or_timing_out_docker_call_names_the_step_and_cleans_up(
    world: World,
    caplog: pytest.LogCaptureFixture,
    subcommand: str,
    outcome: ProcessResult | Exception,
    step: str,
) -> None:
    world.docker.script(subcommand, outcome)
    with caplog.at_level(logging.WARNING), pytest.raises(SandboxError):
        with world.sandbox():
            pytest.fail("must not enter")
    assert any(r.levelno == logging.ERROR and step in r.message for r in caplog.records)
    assert world.leftovers() == []
    assert world.calls("rm")[-1].argv[2] == "-f"


def test_a_missing_docker_is_a_sandbox_error_with_a_warning(
    world: World, caplog: pytest.LogCaptureFixture
) -> None:
    world.docker.script("create", docker_missing())
    with caplog.at_level(logging.WARNING), pytest.raises(SandboxError, match="docker"):
        with world.sandbox():
            pytest.fail("must not enter")
    assert any(r.levelno == logging.ERROR for r in caplog.records)
    assert world.leftovers() == []


def test_an_os_error_while_copying_the_staged_files_is_a_sandbox_error(
    world: World, caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    def full_disk(*_args: object, **_kwargs: object) -> None:
        raise OSError("no space left on device")

    monkeypatch.setattr(container_stage.shutil, "copy2", full_disk)
    with caplog.at_level(logging.WARNING), pytest.raises(SandboxError, match="no space"):
        with world.sandbox():
            pytest.fail("must not enter")
    assert any("copy the build files" in r.message for r in caplog.records)
    assert world.leftovers() == []


def test_an_over_long_socket_path_is_a_sandbox_error_with_a_warning(
    world: World, caplog: pytest.LogCaptureFixture
) -> None:
    deep = world.root / ("d" * 90)
    with caplog.at_level(logging.WARNING), pytest.raises(SandboxError, match="socket path"):
        with world.sandbox(root=deep):
            pytest.fail("must not enter")
    assert any("relay" in r.message for r in caplog.records)
    assert world.leftovers(deep) == []


def test_a_case_only_filename_clash_that_leaves_git_status_dirty_is_refused(parent: Path) -> None:
    probe = parent / "probe"
    probe.write_text("x")
    if (parent / "PROBE").exists() is False:
        pytest.skip("the file system is case-sensitive, so the clash cannot occur")
    clash_parent = parent / "clash"
    clash_parent.mkdir()
    clash = make_world(clash_parent, build_image(clash_parent, case_clash=True))
    with pytest.raises(SandboxError, match="not clean"):
        with clash.sandbox():
            pytest.fail("must not enter")
    assert clash.leftovers() == []


def test_a_tracked_instruction_file_is_refused_and_not_overwritten(
    parent: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tracked_parent = parent / "tracked"
    tracked_parent.mkdir()
    image = build_image(tracked_parent)
    (image.repo / "CLAUDE.md").write_text("the project's own\n")
    git(image.repo, "add", "CLAUDE.md")
    git(image.repo, "commit", "-q", "-m", "claude")
    image = Image(
        image.repo, git(image.repo, "rev-parse", "HEAD~1"), git(image.repo, "rev-parse", "HEAD")
    )
    tracked = make_world(tracked_parent, image)
    # The base commit is the image HEAD itself here, so only the tracked file is in question.
    tracked.image = Image(image.repo, image.head, image.head)
    written: list[Path] = []
    monkeypatch.setattr(container_sandbox, "write_instruction_files", written.append)
    with pytest.raises(InstructionFileTracked, match=r"CLAUDE\.md"):
        with tracked.sandbox():
            pytest.fail("must not enter")
    assert written == []
    assert tracked.leftovers() == []


def test_the_instruction_files_and_review_files_never_reach_git_status_or_a_commit(
    world: World,
) -> None:
    with world.sandbox() as sandbox:
        tree = sandbox.tree
        assert (tree / "CLAUDE.md").is_file() and (tree / "AGENTS.md").is_file()
        (tree / REVIEWS_DIR).mkdir(parents=True)
        (tree / REVIEWS_DIR / "x.md").write_text("review\n")
        (tree / "fix.py").write_text("fixed = True\n")
        assert git(tree, "status", "--porcelain") == "?? fix.py"
        git(tree, "add", "-A")
        git(tree, "commit", "-q", "-m", "fix")
        committed = git(tree, "show", "--name-only", "--format=", "HEAD").split()
        assert committed == ["fix.py"]
        assert not (sandbox.home / "bin" / "testbed").is_relative_to(tree)


def test_the_producer_branch_can_be_checked_out_after_enter(world: World) -> None:
    with world.sandbox() as sandbox:
        sandbox.checkout_branch(PRODUCER_BRANCH)
        assert git(sandbox.tree, "branch", "--show-current") == PRODUCER_BRANCH


def test_the_producer_environment_has_no_docker_and_may_connect_only_to_the_relay(
    world: World,
) -> None:
    with world.sandbox() as sandbox:
        environment = sandbox.producer_env(ProfileName.SDK)
        assert (sandbox.home / "bin" / "testbed").is_file()
        assert not (sandbox.home / "bin" / "docker").exists()
        assert not any(name.upper().startswith("DOCKER") for name in environment)
        # The system directories are the host's: on Linux they can hold docker itself
        # (/usr/bin/docker). Squadron adds no directory with docker; the confinement
        # denies the socket (test_testbed_relay_live.py proves that live).
        added = [
            Path(entry) for entry in environment["PATH"].split(":") if entry not in SYSTEM_PATH_DIRS
        ]
        assert not any((directory / "docker").exists() for directory in added)
        config = sandbox.home / ".config" / "squadron" / "config.toml"
        with config.open("rb") as handle:
            settings = json.loads(tomllib.load(handle)[CLAUDE_SETTINGS_KEY])
        assert settings["sandbox"]["network"]["allowUnixSockets"] == [
            str(sandbox.home / "testbed.sock")
        ]
        wrapper_interpreter = (sandbox.home / "bin" / "testbed").read_text().splitlines()[0]
        assert wrapper_interpreter == f"#!{sys.executable}"


def test_the_container_runs_without_network_with_labels_and_the_tree_mounted(world: World) -> None:
    with world.sandbox() as sandbox:
        (run,) = world.calls("run")
        argv = run.argv
        assert argv[argv.index("--network") + 1] == "none"
        assert argv[argv.index("--name") + 1] == SANDBOX_ID
        assert f"{CONTAINER_ROOT_LABEL}={world.root}" in argv
        assert f"{CONTAINER_SANDBOX_LABEL}={SANDBOX_ID}" in argv
        assert f"{sandbox.tree}:/testbed" in argv
        assert run.timeout == 7


def test_the_identity_comes_from_the_image_the_container_python_and_the_docker_version(
    world: World,
) -> None:
    with world.sandbox() as sandbox:
        identity = sandbox.identity
        assert identity.lockfile_path == IMAGE
        assert identity.lockfile_sha256 == "ab" * 32
        assert identity.interpreter_version == "3.9.19"
        assert identity.installer_version == "28.1.1"
        assert identity.platform.startswith("linux/amd64 on ")
        (exec_call,) = world.calls("exec")
        assert exec_call.argv[2:5] == ("-w", "/testbed", SANDBOX_ID)
        assert any("conda activate testbed || exit" in part for part in exec_call.argv), (
            "the probe's python is the activated environment's"
        )
        assert sandbox.container_output("echo hi", 5) == "3.9.19\n"


def test_a_clean_exit_removes_the_tree_home_output_directory_and_lock(world: World) -> None:
    with world.sandbox() as sandbox:
        tree, home, out = sandbox.tree, sandbox.home, sandbox.output_dir
        assert tree.exists() and home.exists() and out.exists()
    assert world.calls("rm")[-1].argv[2] == "-f"
    assert not (tree.exists() or home.exists() or out.exists())
    assert world.leftovers() == []


def test_a_stage_container_that_is_already_gone_does_not_keep_the_files(world: World) -> None:
    # `docker rm -f` of a container that does not exist prints an error but exits 0.
    gone = docker_ok(stderr=f"Error response from daemon: No such container: {SANDBOX_ID}-stage")
    world.docker.script("rm", docker_ok(), gone)
    with world.sandbox():
        pass
    assert world.leftovers() == []


def test_leaving_by_exception_removes_the_container_and_the_files(world: World) -> None:
    with pytest.raises(ValueError, match="boom"):
        with world.sandbox():
            raise ValueError("boom")
    assert world.calls("rm")[-1].argv[-2:] == (SANDBOX_ID, f"{SANDBOX_ID}-stage")
    assert world.leftovers() == []


def test_a_kept_sandbox_still_loses_its_container(world: World) -> None:
    with world.sandbox() as sandbox:
        sandbox.keep()
    assert world.calls("rm")[-1].argv[2] == "-f"
    assert {SANDBOX_ID, f"{SANDBOX_ID}.lock", f"{SANDBOX_ID}.home"} <= set(world.leftovers())


def test_a_failing_docker_rm_on_exit_leaves_the_tree_and_lock_with_a_warning(
    world: World, caplog: pytest.LogCaptureFixture
) -> None:
    world.docker.script("rm", docker_ok(), docker_failed(code=1, stderr="daemon gone"))
    with caplog.at_level(logging.WARNING):
        with world.sandbox():
            pass
    assert {SANDBOX_ID, f"{SANDBOX_ID}.lock"} <= set(world.leftovers())
    assert any(r.levelno == logging.WARNING and "daemon gone" in r.message for r in caplog.records)
