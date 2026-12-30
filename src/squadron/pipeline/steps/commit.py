"""Commit step type — a guarded commit of named paths (#292), or a fix revision commit.

``commit: { paths: [globs], message: "..." }`` stages and commits only changed or
untracked files matching ``paths``, and refuses when any other file changed, when HEAD
moved since the run started, or when the branch is not the integration target.

``commit: { commit_subject: fix-revision, message: "..." }`` (slice 429 D4) commits every
changed path except review files. It names no paths, needs no Context Forge and is not
guarded: a fix pipeline's HEAD has always moved since the run started.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import cast

from squadron.pipeline.commit_plan import MESSAGE_PARAM, PATHS_PARAM, SUBJECT_PARAM, CommitSubject
from squadron.pipeline.dispatch_keys import path_error
from squadron.pipeline.guarded_commit import GUARDED_PARAM
from squadron.pipeline.models import StepConfig, ValidationError
from squadron.pipeline.steps import StepTypeName, register_step_type

_KNOWN_KEYS = frozenset({PATHS_PARAM, MESSAGE_PARAM, SUBJECT_PARAM})

# Records one validation error: ``fail(field, message)``.
_Fail = Callable[[str, str], None]


class CommitStepType:
    """Step type that expands to one commit action."""

    @property
    def step_type(self) -> str:
        return StepTypeName.COMMIT

    @property
    def known_keys(self) -> frozenset[str]:
        return _KNOWN_KEYS

    def validate(self, config: StepConfig) -> list[ValidationError]:
        errors: list[ValidationError] = []
        cfg = config.config

        def fail(field: str, message: str) -> None:
            errors.append(ValidationError(field=field, message=message, action_type=self.step_type))

        if SUBJECT_PARAM in cfg:
            self._validate_subject(cfg, fail)
        else:
            self._validate_paths(cfg, fail)
        message = cfg.get(MESSAGE_PARAM)
        if not isinstance(message, str) or not message.strip():
            fail(MESSAGE_PARAM, f"'{MESSAGE_PARAM}' must be a non-empty string")
        return errors

    @staticmethod
    def _validate_subject(cfg: dict[str, object], fail: _Fail) -> None:
        if cfg.get(SUBJECT_PARAM) != CommitSubject.FIX_REVISION.value:
            fail(
                SUBJECT_PARAM,
                f"'{SUBJECT_PARAM}' must be '{CommitSubject.FIX_REVISION.value}' on a commit step, "
                f"got {cfg.get(SUBJECT_PARAM)!r}",
            )
        if PATHS_PARAM in cfg:
            fail(PATHS_PARAM, f"'{PATHS_PARAM}' and '{SUBJECT_PARAM}' cannot be given together")

    @staticmethod
    def _validate_paths(cfg: dict[str, object], fail: _Fail) -> None:
        paths = cfg.get(PATHS_PARAM)
        if not isinstance(paths, list) or not paths:
            fail(
                PATHS_PARAM,
                f"'{PATHS_PARAM}' must be a non-empty list of repo-relative globs "
                f"(or give '{SUBJECT_PARAM}: {CommitSubject.FIX_REVISION.value}')",
            )
            return
        for entry in cast(list[object], paths):
            if not isinstance(entry, str):
                fail(PATHS_PARAM, f"'{PATHS_PARAM}' entries must be strings, got {entry!r}")
            elif (problem := path_error(entry)) is not None:
                fail(PATHS_PARAM, problem)

    def needs_context_forge(self, config: StepConfig) -> bool:
        """The guarded form reads the integration target; the fix-revision form does not."""
        return SUBJECT_PARAM not in config.config

    def expand(self, config: StepConfig) -> list[tuple[str, dict[str, object]]]:
        cfg = config.config
        if SUBJECT_PARAM in cfg:
            return [("commit", {SUBJECT_PARAM: cfg[SUBJECT_PARAM], MESSAGE_PARAM: cfg[MESSAGE_PARAM]})]
        return [
            (
                "commit",
                {
                    PATHS_PARAM: cfg[PATHS_PARAM],
                    MESSAGE_PARAM: cfg[MESSAGE_PARAM],
                    GUARDED_PARAM: True,
                },
            )
        ]


register_step_type(StepTypeName.COMMIT, CommitStepType())
