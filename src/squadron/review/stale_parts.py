"""Archive the saved reviews a complete review run no longer writes (#421, #351).

A split tasks review saves one ``part-N`` file per task file, an unsplit one a single
unsuffixed file. When the split changes, the files of the old split stay behind and are
read as current: context-forge's gate evaluates every part it finds.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence
from pathlib import Path

from squadron.review.parts import unsplit_stem
from squadron.review.persistence import archive_existing_review

_logger = logging.getLogger(__name__)


def archive_stale_parts(saved: Sequence[Path]) -> list[Path]:
    """Move saved reviews of the same document set that ``saved`` replaces to ``archive/``.

    ``saved`` is every file one run wrote. Call only when the run covered the whole
    breakdown and saved every part: after a partial run the older files are still the
    best record there is. Only files of the format it wrote are moved: a ``--json`` run
    leaves no markdown review to take an old one's place. Returns the files moved; one that could
    not be is logged and left in place.
    """
    if not saved:
        return []
    written = {path.stem for path in saved}
    base = unsplit_stem(saved[0].stem)
    moved: list[Path] = []
    try:
        stale = [
            path
            for path in sorted(saved[0].parent.iterdir())
            if path.suffix == saved[0].suffix
            and path.stem not in written
            and unsplit_stem(path.stem) == base
        ]
        for path in stale:
            if archive_existing_review(path):  # logs its own failure
                path.unlink()
                moved.append(path)
    except OSError:
        # The reviews themselves are saved, so a failed clean-up must not fail the run.
        _logger.exception("review: could not archive the old review parts beside %s", saved[0])
    return moved
