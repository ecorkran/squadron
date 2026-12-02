"""Public-case records (slice 429 D3, D8, Database / Storage Schema).

A ``PublicQualification`` is one attempt to qualify a borrowed SWE-bench instance: its image
pulled, a container sandbox entered on it, and the harness resolved its gold patch. A
``PublicGrade`` is one replay graded by the set's own harness. The enums and the id formulas
live here once; the record store is ``public_case_store``.

Only a qualified record or one of ``FINAL_REJECTIONS`` is stored. A rejection a retry can
change is logged and counted by import, never stored, so the next import tries it again.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Self

from pydantic import BaseModel, ConfigDict, model_validator

from squadron.metrology.benchmark_models import QualificationOutcome
from squadron.metrology.benchmark_replay_enums import AbsenceClass, ReplayArm
from squadron.metrology.grade_models import (
    GRADE_ABSENCE_CLASS,
    GradeAbsence,
    check_detail,
    sha256_of_canonical_json,
)
from squadron.metrology.replay_models import ProducerConfigRef

PUBLIC_QUALIFICATION_ID_PREFIX = "pubqual-"
#: Written as the environment segment of an id when no sandbox was entered.
PUBLIC_QUALIFICATION_NO_ENVIRONMENT = "pre"
_CANDIDATE_DIGITS = 16
_ENVIRONMENT_DIGITS = 12


class PublicRejection(StrEnum):
    """Why a public candidate did not qualify (D3); the values are stored on the record."""

    PULL_FAILED = "pull_failed"
    PULL_TIMEOUT = "pull_timeout"
    SANDBOX_FAILED = "sandbox_failed"
    NO_EDITABLE_DISTRIBUTION = "no_editable_distribution"
    SEVERAL_EDITABLE_DISTRIBUTIONS = "several_editable_distributions"
    INSTRUCTION_FILE_TRACKED = "instruction_file_tracked"
    GOLD_NOT_RESOLVED = "gold_not_resolved"
    GOLD_TIMEOUT = "gold_timeout"
    HARNESS_FAILED = "harness_failed"


#: The rejections a retry cannot change, so they are stored and skipped by the next import.
FINAL_REJECTIONS = frozenset(
    {
        PublicRejection.GOLD_NOT_RESOLVED,
        PublicRejection.NO_EDITABLE_DISTRIBUTION,
        PublicRejection.SEVERAL_EDITABLE_DISTRIBUTIONS,
        PublicRejection.INSTRUCTION_FILE_TRACKED,
    }
)


@dataclass(frozen=True)
class PublicCandidateKey:
    """The four fields known before a pull; a stored record matching them is skipped."""

    instance_id: str
    row_digest: str
    image_reference: str
    harness_version: str


def public_candidate_key(
    instance_id: str, row_digest: str, image_reference: str, harness_version: str
) -> PublicCandidateKey:
    return PublicCandidateKey(instance_id, row_digest, image_reference, harness_version)


def public_qualification_id(key: PublicCandidateKey, environment_digest: str | None) -> str:
    """``pubqual-<candidate fields digest 16>-<environment digest 12 or "pre">``."""
    candidate = sha256_of_canonical_json(
        {
            "instance_id": key.instance_id,
            "row_digest": key.row_digest,
            "image_reference": key.image_reference,
            "harness_version": key.harness_version,
        }
    )
    environment = (
        PUBLIC_QUALIFICATION_NO_ENVIRONMENT
        if environment_digest is None
        else environment_digest[:_ENVIRONMENT_DIGITS]
    )
    return f"{PUBLIC_QUALIFICATION_ID_PREFIX}{candidate[:_CANDIDATE_DIGITS]}-{environment}"


class PublicQualification(BaseModel):
    """One qualification attempt for a public instance (D3)."""

    model_config = ConfigDict(frozen=True)

    instance_id: str
    row_digest: str
    image_reference: str
    #: ``None`` when the image never pulled.
    image_id: str | None
    #: The sandbox's environment identity digest; ``None`` when no sandbox was entered.
    environment_digest: str | None
    harness_version: str
    dataset_revision: str
    #: The one editable distribution found in the container; ``None`` before that is known.
    distribution_name: str | None
    wall_seconds: float
    outcome: QualificationOutcome
    case_id: str | None = None
    rejection: PublicRejection | None = None
    detail: str = ""
    created_at: datetime

    @model_validator(mode="after")
    def _outcome_matches_fields(self) -> Self:
        qualified = self.outcome is QualificationOutcome.QUALIFIED
        rejected = self.outcome is QualificationOutcome.REJECTED
        if qualified != (self.case_id is not None):
            raise ValueError("case_id is set exactly when the outcome is qualified")
        if rejected != (self.rejection is not None):
            raise ValueError("rejection is set exactly when the outcome is rejected")
        check_detail(self.detail)
        return self

    @property
    def candidate_key(self) -> PublicCandidateKey:
        return public_candidate_key(
            self.instance_id, self.row_digest, self.image_reference, self.harness_version
        )

    @property
    def record_id(self) -> str:
        return public_qualification_id(self.candidate_key, self.environment_digest)


class PassCount(BaseModel):
    """Passed and total of one of an instance's test lists, from the harness report."""

    model_config = ConfigDict(frozen=True)

    passed: int
    total: int

    @model_validator(mode="after")
    def _passed_within_total(self) -> Self:
        if not 0 <= self.passed <= self.total:
            raise ValueError(f"passed {self.passed} is not within total {self.total}")
        return self


class PublicGrade(BaseModel):
    """One replay graded by the set's own harness (D8).

    A grade has a result (``resolved`` and both counts) or an absence with a detail, never
    both. ``grader_digest`` is the digest of the harness version and dataset revision.
    """

    model_config = ConfigDict(frozen=True)

    benchmark_id: str
    replay_id: str
    case_id: str
    config: ProducerConfigRef
    arm: ReplayArm
    sample: int
    grader_digest: str
    resolved: bool | None
    fail_to_pass: PassCount | None
    pass_to_pass: PassCount | None
    #: How many of the set's test files the replay's diff edits; the harness overwrites them.
    test_files_edited: int
    absence: GradeAbsence | None
    detail: str | None
    harness_version: str
    #: ``None`` when the image was not available to read an id from.
    image_id: str | None
    wall_seconds: float
    created_at: datetime

    @model_validator(mode="after")
    def _result_or_absence(self) -> Self:
        result = (self.resolved, self.fail_to_pass, self.pass_to_pass)
        if self.absence is None:
            if any(part is None for part in result):
                raise ValueError("a grade with no absence has resolved and both test counts")
        else:
            if any(part is not None for part in result):
                raise ValueError("a grade with an absence carries no result")
            if not self.detail:
                raise ValueError("a grade with an absence needs a detail")
        check_detail(self.detail)
        return self

    @property
    def absence_class(self) -> AbsenceClass | None:
        """Harness or config, by the one table 425 keeps; ``None`` for a graded replay."""
        return None if self.absence is None else GRADE_ABSENCE_CLASS[self.absence]
