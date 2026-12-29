"""The list of a review's findings that a fix prompt carries (slices 303, 943, 955)."""

from __future__ import annotations

from squadron.pipeline.actions.review_outputs import finding_input_file
from squadron.pipeline.models import ActionResult
from squadron.review.outcomes.answers import finding_label, numbered, outcome_instruction

# Marks a finding a later review round carried forward from an earlier one (slice 954 D7).
CARRIED_FINDING_LABEL = "(carried: still open after the last round)"

# Appended to every findings list so revise rounds can cut, not only add (slice 943).
REVISE_GUIDANCE = (
    "Resolve each finding in one of three ways, with the smallest change that "
    "satisfies it.\n"
    "- Decide: the finding shows a design choice the artifact gets wrong or leaves "
    "open. Change the design. Removing or simplifying is as valid as adding.\n"
    "- Test: the finding is an edge case of behavior the artifact already decides "
    "(an input form, a missing or damaged file, a step that fails partway). In a "
    "design, add one line to its Test Cases section: the case and the expected "
    "result, which the task breakdown turns into a test. In a task file, add the case "
    "to the test task that covers it. Do not write the case into the design's prose.\n"
    "- Cut: the finding is about scope the artifact's plan does not require. Remove "
    "it, or defer it and record the deferral as a GitHub issue named in the artifact. "
    "If you cannot create the issue, write `issue not filed` where its number would "
    "go and say so in your reply; never write an issue number GitHub did not return "
    "to you.\n"
    "Resolve CONCERN and FAIL findings. A NOTE or PASS finding needs no change: act "
    "on a NOTE only to correct a wrong fact or remove text, and never add material "
    "for one.\n"
    "Do not add material no finding asks for."
)


def findings_block(review: ActionResult, *, labelled: bool = False) -> str:
    """A fix prompt listing *review*'s findings.

    A review with no findings (e.g. a clean PASS with nothing to act on)
    yields an initial-improvement instruction rather than an empty list.

    With ``labelled``, each finding opens with its number and the block ends
    asking for one outcome line per finding (slice 955 D3).
    """
    findings = numbered(review.findings)
    if not findings:
        return (
            "The prior review found no actionable findings. Perform "
            "an initial improvement pass on the artifact."
        )
    lines = [
        f"Address the following findings from the prior review (verdict: {review.verdict}):",
        "",
    ]
    for number, finding in findings:
        label = f"{finding_label(number)} " if labelled else ""
        severity = finding.get("severity", "NOTE")
        summary = finding.get("summary", "")
        if finding.get("carried_from") is not None:
            summary = f"{CARRIED_FINDING_LABEL} {summary}"
        location = finding.get("location")
        loc_suffix = f" ({location})" if location else ""
        # A split review tags each finding with the part file it came from.
        part_file = finding_input_file(finding)
        file_suffix = f" — {part_file}" if part_file else ""
        conflict = finding.get("conflicts_with")
        conflict_suffix = f" — conflicts with {conflict}" if conflict else ""
        lines.append(f"- {label}[{severity}] {summary}{loc_suffix}{file_suffix}{conflict_suffix}")
    lines.extend(["", REVISE_GUIDANCE])
    if labelled:
        lines.extend(["", outcome_instruction()])
    return "\n".join(lines)
