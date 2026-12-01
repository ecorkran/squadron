"""Record the Project Manager's acceptance of an exhausted loop (issue #404).

``sq run --resume <id> --decision accept`` completes a loop whose review never met
its bar. That decision lived only in run state, so Context Forge, which gates the
next phase on the review file, still read the review as failed. Accepting now stamps
``pmAccepted: YYYYMMDD`` into each review file the loop left short. The verdict is
left as the reviewer wrote it: an accepted FAIL is still a FAIL, with a decision on it.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping
from datetime import date
from pathlib import Path

from squadron.documents.frontmatter import read_frontmatter, update_frontmatter
from squadron.pipeline.actions.review_outputs import latest_review, review_files
from squadron.pipeline.models import ActionResult
from squadron.review.models import Verdict

_logger = logging.getLogger(__name__)

#: The review frontmatter key Context Forge reads as "the Project Manager accepted this".
PM_ACCEPTED_KEY = "pmAccepted"
_VERDICT_KEY = "verdict"
_DATE_FORMAT = "%Y%m%d"


def stamp_pm_acceptance(review: ActionResult, cwd: str, *, today: date) -> list[str]:
    """Stamp ``pmAccepted`` on every saved file of ``review`` whose verdict is not PASS.

    Returns the paths stamped, as the review recorded them. A file that is missing or
    whose frontmatter cannot be read is logged at WARNING and skipped: the accept
    still stands in run state, and Context Forge will name the unstamped review when
    it next gates on it.
    """
    stamp = today.strftime(_DATE_FORMAT)
    stamped: list[str] = []
    for recorded in review_files(review):
        path = Path(cwd) / recorded
        try:
            frontmatter = read_frontmatter(path)
        except (OSError, UnicodeDecodeError) as exc:
            # The decision is not lost (run state holds it); only its record is.
            _logger.warning("loop accept: could not read %s, so it is not stamped: %s", path, exc)
            continue
        if frontmatter is None:
            _logger.warning("loop accept: %s has no frontmatter, so it is not stamped", path)
            continue
        if str(frontmatter.get(_VERDICT_KEY, "")) == Verdict.PASS.value:
            continue
        # An int, so YAML writes it unquoted like dateCreated and dateUpdated.
        update_frontmatter(path, {PM_ACCEPTED_KEY: int(stamp)}, today=stamp)
        stamped.append(recorded)
    if not stamped:
        _logger.warning("loop accept: no review file was stamped %s", PM_ACCEPTED_KEY)
    return stamped


def record_decision_accept(prior_outputs: Mapping[str, ActionResult], cwd: str) -> list[str]:
    """Stamp the review an accepted loop stopped on: the latest one in scope.

    No round runs on ``--decision accept``, so that review is in ``prior_outputs``,
    restored from the paused run.
    """
    review = latest_review(list(prior_outputs.values()))
    if review is None:
        _logger.warning("loop accept: no review in scope, so no file is stamped %s", PM_ACCEPTED_KEY)
        return []
    return stamp_pm_acceptance(review, cwd, today=date.today())
