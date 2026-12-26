"""Runs and background reviews together: which store has an id (slice 484).

Both kinds are followed, listed and pruned with the same commands. This module finds and
gathers their records; ``run_outcome.py`` and ``run_listing.py`` build the documents.
"""

from __future__ import annotations

from squadron.pipeline.background_review import BackgroundReviewStore
from squadron.pipeline.state import StateManager


def find_store(
    run_id: str, runs: StateManager, reviews: BackgroundReviewStore
) -> StateManager | BackgroundReviewStore:
    """The store that has *run_id*; the run store when neither has, to report ``not_found``."""
    if not runs.has_record(run_id) and reviews.has_record(run_id):
        return reviews
    return runs
