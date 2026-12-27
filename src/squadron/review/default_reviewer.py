"""The reviewer a review runs with when nothing names one.

Code review has one default everywhere: Sonnet 5.6 at high effort, for ``sq review code``,
``sq review pr`` and a pipeline step that names no model. The recipe is that model plus a filter on
which findings set the verdict; where a recipe is refused, the same model runs alone.
"""

from __future__ import annotations

from squadron.review.templates import BuiltinReviewTemplate, ReviewTemplate

#: The ``code`` template's own ``model:`` is never used as a default. It stays ``haiku-xhigh``
#: because it is part of the template hash that identifies stored benchmark stages (437).
CODE_REVIEW_RECIPE = "sonnet-high-behavior"
#: The recipe's only reviewer (a test holds the two together).
CODE_REVIEW_MODEL = "sonnet-high"

#: What ``sq review pr --judge`` sorts the findings with. The trial and the measurement of the
#: sort (390) ran this alias, which sets no effort level: the higher effort of the reviewer is
#: not what was measured.
PR_JUDGE_MODEL = "sonnet"


def default_code_reviewer(*, recipe_can_run: bool) -> str:
    """The default code reviewer. A recipe is refused with no diff, no tools or a profile."""
    return CODE_REVIEW_RECIPE if recipe_can_run else CODE_REVIEW_MODEL


def default_reviewer(template: ReviewTemplate, *, recipe_can_run: bool) -> str | None:
    """The default reviewer for *template*: the code default, else the template's own model."""
    if template.name == BuiltinReviewTemplate.CODE:
        return default_code_reviewer(recipe_can_run=recipe_can_run)
    return template.model
