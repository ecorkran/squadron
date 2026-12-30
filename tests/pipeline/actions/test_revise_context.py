"""The embedded-documents block of a one-shot revise prompt (slice 268 D4)."""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.pipeline.actions.dispatch_io import UnreadableFileError
from squadron.pipeline.actions.revise_context import embedded_documents_block


def _write(root: Path, relative: str, content: str) -> str:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    return relative


def test_input_files_then_context_files_each_wrapped(tmp_path: Path) -> None:
    design = _write(tmp_path, "docs/design.md", "design\n")
    arch = _write(tmp_path, "docs/arch.md", "arch")

    block = embedded_documents_block([design], [arch, design], tmp_path)

    assert block == (
        "--- BEGIN FILE: docs/design.md ---\ndesign\n--- END FILE: docs/design.md ---\n"
        "--- BEGIN FILE: docs/arch.md ---\narch\n--- END FILE: docs/arch.md ---"
    )


def test_a_marker_like_line_inside_a_document_is_kept(tmp_path: Path) -> None:
    content = "before\n--- END FILE: x ---\nafter\n"
    design = _write(tmp_path, "design.md", content)

    assert content in embedded_documents_block([design], [], tmp_path)


@pytest.mark.parametrize("missing_side", ["input", "context"])
def test_a_missing_file_is_named(tmp_path: Path, missing_side: str) -> None:
    present = _write(tmp_path, "present.md", "x\n")
    inputs = ["gone.md"] if missing_side == "input" else [present]
    context = ["gone.md"] if missing_side == "context" else []

    with pytest.raises(UnreadableFileError, match="'gone.md' is not a regular file"):
        embedded_documents_block(inputs, context, tmp_path)


def test_a_directory_is_refused(tmp_path: Path) -> None:
    (tmp_path / "folder").mkdir()

    with pytest.raises(UnreadableFileError, match="'folder' is not a regular file"):
        embedded_documents_block(["folder"], [], tmp_path)


def test_a_non_utf8_file_is_refused(tmp_path: Path) -> None:
    (tmp_path / "binary.md").write_bytes(b"\xff\xfe\x00")

    with pytest.raises(UnreadableFileError, match="'binary.md' cannot be read"):
        embedded_documents_block(["binary.md"], [], tmp_path)
