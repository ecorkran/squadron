"""Param keys the executor sets itself, never a pipeline or ``-p`` (slice 197 D8, D9).

Defined once here. They are rejected wherever params enter a run, so a value under
one of these keys always came from a checkpoint resolution or an item-resume decision.
"""

from __future__ import annotations

from squadron.pipeline.step_effort import STEP_EFFORT_KEY

# Instructions prepended to every dispatch prompt in scope (checkpoint resolution,
# ``sq run --resume … --instructions``).
OVERRIDE_INSTRUCTIONS = "override_instructions"
# Set by ``--decision accept``: the item's revise loop counts as met with no rounds.
ACCEPT_DECISION = "accept_decision"
# Set on the step ``sq run --resume`` restarts when it paused for a person (an action
# returned ``awaits_human``). That step did not finish, so an ``existing: keep``
# implement step must dispatch again even though its branch already has commits.
RESUMED_FROM_HANDOFF = "resumed_from_handoff"
# Set by ``sq run --max-cost`` (#241). Kept in the run's params so a resume keeps the
# cap; a resume's own ``--max-cost`` replaces it.
RUN_MAX_COST = "run_max_cost_usd"
# Set by ``sq run --io-dir`` (#292): the absolute directory dispatch steps read
# ``prompt_files`` from and write ``reply_file``/``delivered_prompt_file`` to.
RUN_IO_DIR = "run_io_dir"
# Set by the executor at the start of each invocation (fresh run or resume): the HEAD a
# guarded ``commit`` step requires to be unchanged (#292).
RUN_START_HEAD = "run_start_head"
# The HEAD the run first started from (slice 429 D4). ``sq run`` records it in the run's
# params when it creates the run, so a resume keeps it; the executor sets it only when the
# params lack one. A slice-less review with no diff of its own reads every commit since.
RUN_FIRST_HEAD = "run_first_head"
# Set by ``sq run --producer-only`` (slice 424). Kept in the run's params so a resume
# re-applies the producer-only transform and never grows the other steps back.
RUN_PRODUCER_ONLY = "run_producer_only"
# Set by ``sq run --until`` (slice 428): the name of the top-level step the run stops after.
# Kept in the run's params so a resume re-applies the cut and never grows the later steps back.
RUN_UNTIL = "run_until"
# Set only while a loop resumed from a parent-conflict pause runs (slice 438): the Project
# Manager's ruling, or empty when the resume gave none. Its presence skips the conflict
# check on the resumed round; the executor pops it when the loop's rounds end.
PARENT_CONFLICT_RULING = "parent_conflict_ruling"

# Once chose the model of every step without one (#481). Nothing reads it now, so it is
# refused: the run would go on with another model and not say so.
REMOVED_STEP_MODEL = "step_model"

# Each reserved key and the CLI flag that sets it, for the rejection message.
RESERVED_PARAMS: dict[str, str] = {
    OVERRIDE_INSTRUCTIONS: "--instructions",
    ACCEPT_DECISION: "--decision accept",
    RESUMED_FROM_HANDOFF: "sq run --resume (it is set automatically for a hand-off pause)",
    RUN_MAX_COST: "--max-cost",
    RUN_IO_DIR: "--io-dir",
    RUN_START_HEAD: "nothing (sq run records it when the run starts)",
    RUN_FIRST_HEAD: "nothing (sq run records it when the run is created)",
    RUN_PRODUCER_ONLY: "--producer-only",
    RUN_UNTIL: "--until",
    REMOVED_STEP_MODEL: "--model, or a step's 'model:' key",
    PARENT_CONFLICT_RULING: "--instructions (on a parent-conflict pause)",
    STEP_EFFORT_KEY: "an 'effort:' key on the step",
}

# What ``sq run`` was told for the whole run, so an item resume keeps it too (#475): without
# ``--until`` the item's rerun goes on into steps the run never had, and without the cap it
# may spend any amount.
RUN_WIDE_PARAMS = frozenset({RUN_MAX_COST, RUN_IO_DIR, RUN_PRODUCER_ONLY, RUN_UNTIL})


def reserved_param_error(key: str) -> str | None:
    """The rejection message for a reserved *key*; ``None`` when it is not reserved."""
    flag = RESERVED_PARAMS.get(key)
    return None if flag is None else f"'{key}' is reserved; use {flag}"


def model_param(params: dict[str, object]) -> str | None:
    """A resumed run's ``model`` param as the resolver's CLI override; ``None`` without one."""
    model = params.get("model")
    return str(model) if model else None
