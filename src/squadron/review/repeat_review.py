"""What a repeated review of a whole slice shows (slice 204 D1).

A template hides some file types from the reviewer, and the slice's first review vouches for
the whole tree all the same. A later whole-slice review may not do that for a hidden file that
changed since the review it replaces: nobody would ever read the change.
"""

from __future__ import annotations

import dataclasses
from pathlib import Path

from squadron.review.code_content import NOT_CODE, hidden_code_changed, project_prefix
from squadron.review.saved_review import SavedReviewError, read_saved_review, vouched_tree
from squadron.review.templates import ReviewTemplate


def template_for_whole_slice(
    template: ReviewTemplate, review_path: Path, end_tree: str | None, cwd: str
) -> ReviewTemplate:
    """The template for a review of a whole slice whose range ends at ``end_tree``.

    ``template`` itself when ``review_path`` does not exist (the first review), or when no
    file it hides changed since the review saved there. Otherwise, and whenever that is not
    known, a copy that hides nothing but the project documents and the development log.
    """
    if not review_path.exists():
        return template
    try:
        reviewed = vouched_tree(read_saved_review(review_path))
    except SavedReviewError:
        reviewed = None  # an unreadable review vouches for nothing, so everything is shown
    if (
        reviewed is not None
        and end_tree is not None
        and not hidden_code_changed(reviewed, end_tree, cwd, template.diff_exclude_patterns or [])
    ):
        return template
    # Any exclusion limits a diff to ``cwd``, so a project in a subdirectory gets none.
    excluded = list(NOT_CODE) if project_prefix(cwd) == "" else None
    return dataclasses.replace(template, diff_exclude_patterns=excluded)
