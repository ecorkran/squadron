"""Why a background start did not happen (slice 482 D4, 484 D3).

``failure.kind`` of the start document, described in docs/COMMANDS.md.
"""

from __future__ import annotations

from enum import StrEnum


class StartFailureKind(StrEnum):
    UNSUPPORTED_PLATFORM = "unsupported_platform"
    RUN_NOT_FOUND = "run_not_found"
    RUN_UNREADABLE = "run_unreadable"
    INVALID_RUN_ID = "invalid_run_id"
    RUN_EXISTS = "run_exists"
    PROMPT_ONLY_RUN = "prompt_only_run"
    RUN_LIVE = "run_live"
    NEEDS_TERMINAL = "needs_terminal"
    NOTHING_TO_RESUME = "nothing_to_resume"
    DIRECTORY_MISSING = "directory_missing"
    DIRECTORY_UNKNOWN = "directory_unknown"
    UNKNOWN_PIPELINE = "unknown_pipeline"
    INVALID_PIPELINE = "invalid_pipeline"
    MISSING_PARAMETER = "missing_parameter"
    INVALID_PARAMETER = "invalid_parameter"
    CLASSIFICATION_FAILED = "classification_failed"
    MISSING_CREDENTIAL = "missing_credential"
    PAUSED_RUN_EXISTS = "paused_run_exists"
    CHECKOUT_LOCKED = "checkout_locked"
    TARGET_NOT_FOUND = "target_not_found"
    NOTHING_TO_REVIEW = "nothing_to_review"
    REVIEW_RUNNING = "review_running"
    GIT_MISSING = "git_missing"
    GIT_FAILED = "git_failed"
    CF_MISSING = "cf_missing"
    CF_FAILED = "cf_failed"
    GH_MISSING = "gh_missing"
    HOST_FAILED = "host_failed"
    LOG_FAILED = "log_failed"
    START_TIMEOUT = "start_timeout"
    START_UNCONFIRMED = "start_unconfirmed"
    START_FAILED = "start_failed"
