"""The documents embedded in a revise prompt for a model that cannot read files (268 D4).

A persistent session still holds the design conversation; a one-shot agent holds nothing, so
its ``feedback: review`` prompt carries the file under revision and the documents it was
written from. This is deliberately not the review path's rule
(``review.tool_support.should_inject_file_bodies``), which injects only when the model has
no ``read_file`` tool: a revise always needs these documents, and reading them costs loop
turns.

Marker lines, not Markdown fences, wrap each file, because the documents contain fences.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from squadron.pipeline.actions.dispatch_io import UnreadableFileError, read_regular_text
from squadron.pipeline.dispatch_keys import path_error

__all__ = ["BEGIN_FILE_MARKER", "END_FILE_MARKER", "LEAD_IN", "embedded_documents_block"]

BEGIN_FILE_MARKER = "--- BEGIN FILE: "
END_FILE_MARKER = "--- END FILE: "
_MARKER_SUFFIX = " ---"
LEAD_IN = "The file to revise and the documents it was written from follow."


def _wrapped(cwd: Path, path: str, label: str) -> str:
    if (problem := path_error(path)) is not None:
        raise UnreadableFileError(f"{label}: {problem}")
    content = read_regular_text(cwd, path, label)
    # The content is verbatim; only the end marker's own line is guaranteed.
    newline = "" if content.endswith("\n") else "\n"
    return (
        f"{BEGIN_FILE_MARKER}{path}{_MARKER_SUFFIX}\n"
        f"{content}{newline}"
        f"{END_FILE_MARKER}{path}{_MARKER_SUFFIX}"
    )


def embedded_documents_block(
    input_files: Sequence[str], context_files: Sequence[str], cwd: Path
) -> str:
    """Each file under revision, then each context file that is not one of them.

    Raises:
        UnreadableFileError: when any of those paths is not acceptable or cannot be read.
    """
    blocks = [_wrapped(cwd, path, "file under revision") for path in input_files]
    blocks += [
        _wrapped(cwd, path, "context document") for path in context_files if path not in input_files
    ]
    return "\n".join(blocks)
