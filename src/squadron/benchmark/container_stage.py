"""The staging checks, the copy and the identity of the container sandbox (slice 429 D5)."""

from __future__ import annotations

import os
import platform
import shutil
from pathlib import Path

from squadron.benchmark.scrubbed_env import SCRUB_SPEC_VERSION
from squadron.metrology.benchmark_environment import EnvironmentIdentity
from squadron.metrology.snapshot_models import SourceLanguage
from squadron.replay.history_free_sandbox import SandboxError

#: The status ``git diff --raw`` gives a file that exists on both sides.
MODIFIED_STATUS = "M"
SHA256_PREFIX = "sha256:"


def require_mode_only(raw_diff: str, base_commit: str) -> None:
    """Raise ``SandboxError`` naming every file *raw_diff* shows changed in more than its mode.

    *raw_diff* is ``git diff --raw --no-abbrev``. The image's HEAD may differ from the dataset's
    base commit in file modes only, which is a modified file whose blob id is unchanged. Raw
    output, not ``--numstat``, because numstat reports every binary file as ``-  -``, mode-only
    or not. Any other difference means the image is not the repository the case describes.
    """
    changed = [path for path in map(_content_change, raw_diff.splitlines()) if path is not None]
    if changed:
        raise SandboxError(
            f"the image's HEAD differs from base commit {base_commit} in content: " + ", ".join(changed)
        )


def _content_change(line: str) -> str | None:
    """The path when raw diff *line* is more than a mode change, else ``None``."""
    meta, _, path = line.partition("\t")
    fields = meta.split()
    if len(fields) != 5:
        return path or line  # not a raw diff entry: refuse rather than guess
    _old_mode, _new_mode, old_blob, new_blob, status = fields
    if status == MODIFIED_STATUS and old_blob == new_blob:
        return None
    return path


def copy_missing_files(stage: Path, tree: Path) -> None:
    """Copy into *tree* every file or symlink of *stage* it lacks, apart from ``.git``.

    These are the installed build files, which git ignores, so the tree has none of them.
    """
    for relative in _entries(stage):
        target = tree / relative
        if os.path.lexists(target):
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(stage / relative, target, follow_symlinks=False)


def environment_identity(
    image_ref: str, image_inspect: list[str], python_version: str, docker_version: str
) -> EnvironmentIdentity:
    """The grader identity of a container: the image is what locks the environment.

    ``image_inspect`` is ``[image id, "<os>/<architecture>"]``. ``lockfile_path`` is the image
    reference and ``lockfile_sha256`` the image id, the container's Python and the Docker
    server give the interpreter and installer, and the platform names the host architecture.
    """
    image_id, container_platform = image_inspect
    return EnvironmentIdentity(
        language=SourceLanguage.PYTHON,
        lockfile_path=image_ref,
        lockfile_sha256=image_id.removeprefix(SHA256_PREFIX),
        interpreter_version=python_version,
        installer_version=docker_version,
        platform=f"{container_platform} on {platform.machine()}",
        scrub_spec_version=SCRUB_SPEC_VERSION,
    )


def _entries(directory: Path) -> list[Path]:
    """Paths relative to *directory* of every file and symlink in it, apart from its ``.git``."""
    found: list[Path] = []
    for current, subdirectories, names in os.walk(directory):
        here = Path(current)
        if here == directory:
            subdirectories[:] = [name for name in subdirectories if name != ".git"]
        for name in [*names, *(n for n in subdirectories if (here / n).is_symlink())]:
            found.append((here / name).relative_to(directory))
    return found
