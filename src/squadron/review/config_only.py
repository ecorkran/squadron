"""What a review of a change with no source files shows.

The ``code`` template hides config files, so a change made only of them (a CI workflow, a
dependency pin) would leave its reviewer nothing. Such a change is reviewed for its config
files; lockfiles, documents and images stay hidden.
"""

from __future__ import annotations

import dataclasses
import logging

from squadron.review.command_review.request import command_exclusions
from squadron.review.git_utils import changed_paths
from squadron.review.templates import ReviewTemplate

_logger = logging.getLogger(__name__)

#: Lockfiles named like config files. The ``*`` also matches directories.
LOCKFILE_PATTERNS = ("*package-lock.json", "*npm-shrinkwrap.json", "*pnpm-lock.yaml")


def template_for_config_only(template: ReviewTemplate, diff: str, cwd: str) -> ReviewTemplate:
    """A copy of ``template`` that shows config files, when they are all ``diff`` has to review.

    ``template`` itself when it already leaves files to review, when the change has no config
    file either, and when git cannot say: the caller's scope check then names the reason.
    """
    patterns = template.diff_exclude_patterns
    if not patterns or changed_paths(diff, cwd, patterns) != []:
        return template
    narrowed = [*command_exclusions(patterns, exclude_docs=False), *LOCKFILE_PATTERNS]
    config_files = changed_paths(diff, cwd, narrowed)
    if not config_files:
        return template
    _logger.info("%s has no source files; reviewing its config files: %s", diff, config_files)
    return dataclasses.replace(template, diff_exclude_patterns=narrowed)
