Runs a multi-step workflow of agents, reviews and revisions from one command.

Run a squadron pipeline via the prompt-only executor.

## Input parsing

Parse `$ARGUMENTS` using this three-step procedure:

1. **Scan** the argument string for known verbosity tokens at the tail end: `-v`, `-vv`, or `--verbose`.
2. **Capture** any matched tokens as `<verbose_flags>` (e.g., `-v` or `-vv`). If none are present, `<verbose_flags>` is an empty string.
3. **Remove** the matched tokens from the argument string.
4. **Scan** the remaining text for the token `--producer-only`. If present, capture it as `<producer_flag>` and remove it; otherwise `<producer_flag>` is an empty string.

The remaining text is split: the first word becomes `<pipeline>`, the rest becomes `<target>`.

If the pipeline name is missing after stripping verbosity tokens, show the usage below and stop.

**Usage:**
```
/sq:run <pipeline> [target] [--producer-only] [-v|-vv]  — run a pipeline (e.g., /sq:run P456 152 -v)
```

---

## Step 0: Validate and Initialize

Run:
```bash
sq run <pipeline> <target> <verbose_flags> <producer_flag> --prompt-only
```

With `--producer-only` the run holds only the pipeline's producer step and stops after it; the stop line is printed by `sq run` when the step is done (`producer-only: stopped after <step> (commit <sha>); skipped: <steps>`).

This initializes the pipeline run and outputs the first step's instructions as JSON. Capture:
- The `run_id` (printed to stderr as `run_id=<value>`)
- The JSON step instructions (printed to stdout)

If the command fails (invalid pipeline, missing params), show the error and stop.

---

## Main Loop

Parse the JSON output. The structure is:

```json
{
  "run_id": "...",
  "step_name": "...",
  "step_type": "...",
  "step_index": 0,
  "total_steps": 6,
  "actions": [
    {
      "action_type": "cf-op|fix-context|dispatch|review|checkpoint|commit|branch|checks|summary|devlog",
      "instruction": "Human-readable description",
      "command": "shell command to run (if applicable)",
      "model": "model alias (if applicable)",
      "model_switch": "/model alias (if applicable)",
      "template": "template name (if applicable)",
      "trigger": "checkpoint trigger (if applicable)",
      "resolved_instructions": "resolved instructions (if applicable)"
    }
  ]
}
```

For each action in the step's `actions` list, execute based on `action_type`:

### cf-op
Run the `command` field via Bash. Example: `cf set phase 4`, `cf build`.

### fix-context
Run the `command` field via Bash (`sq _fix-prompt …`). Its stdout is the assembled context for the next dispatch: keep it and do that work from it, as you would from `cf build` output for a phase step.
If the command exits 1, show its error output and stop; do not continue to the dispatch.

### dispatch
If the `command` field is present:
  Write the assembled context prompt to a temp file via Bash (`mktemp`).
  Replace `{tmp_path}` in the `command` field with the temp file path.
  Run the command via Bash. Capture stdout as the dispatch response.
  Remove the temp file after capture (`rm -f <path>`).
Else:
  This is in-session work — you perform the task described in `instruction`.
  If `model_switch` is present (e.g., `/model opus`), state which model is recommended. Only the user can issue `/model` commands. Do not wait for the switch: continue with the work on the current model.

### review
Run the `command` field via Bash. Example: `sq review slice 152 --model glm53 -v`.
Capture the output. The review will produce a verdict (PASS, CONCERNS, FAIL) and persist the review file automatically.

### checkpoint
Evaluate based on the `trigger` field and the previous review's verdict:
- `on-concerns`: Triggers if verdict is CONCERNS or FAIL
- `on-fail`: Triggers if verdict is FAIL
- `always`: Always triggers
- `never`: Skip (continue automatically)

When a checkpoint triggers, do not run the next action or step until you have dealt with it:

- `always`: stop. The pipeline's author asked for a person's decision at this point. Present the review findings, if there are any, and wait for the user. The run can be resumed later with `sq run --prompt-only --next --resume <run-id>`.
- `on-concerns` or `on-fail`: do not ask the user. Read the review file and decide for each finding whether it is valid (true of the current code or document: check it against the source, do not take the reviewer's word for it) and important (a real bug, wrong behavior, lost or corrupted data, a security hole, a broken contract with another component, or something a user will hit). Fix every finding that is both: for code, write a test that fails for the reason the finding gives, make the change, and run the project's format, lint, typecheck and touched-area tests; for a document, edit the document. If no `commit` action follows in this step, commit the change on the current branch as `fix: {summary}` or `docs: {summary}`. Give each finding you drop one line saying why. Then continue with the next action. A FAIL verdict is never passed over without this evaluation.

Stop at an `on-concerns` or `on-fail` checkpoint only when a finding, or the change that fixes it, is on the hold list. Then say which item it hit and what you recommend.

**Hold list** (the guide's five `BLOCKED` reasons):
- spending money beyond what is already authorized
- credentials or access you do not have
- a deploy, a release, or a merge or push to `main` that nobody has authorized
- an action that cannot be undone
- a change of scope, or of another slice's or repo's contract

### commit
Run the `command` field via Bash. Example: `git add -A && git commit -m 'phase-4: ...'`.

If the `command` contains `{tmp_path}` (a fix commit, `sq _commit --subject fix …`):
  Write your final JSON report from the preceding dispatch to a temp file via Bash (`mktemp`).
  Replace `{tmp_path}` in the `command` field with the temp file path.
  Run the command via Bash, then remove the temp file (`rm -f <path>`).
  If the command exits 1, read its refusal. If it names a defect in the report that you can correct truthfully (a field you left out), correct the report and run the command once more; never change what the report says happened (a test that did not fail first, a gate that did not pass) to get past a refusal. For any other refusal, or a second one, show it and stop; the changes stay in the working tree.

### branch
Run the `command` field via Bash (`sq _branch enter|update|merge …`). On exit 0 it prints where the checkout is now; continue.
If the command exits 1, show its error output and stop. One exception: when `sq _branch merge` says that no review has read some files, or that there is no usable code review, run the `sq review code` command its error names, then run the merge command again.

### checks
If the `sq _branch update` just before this said that the slice's branch `is already merged into` the target, skip this action and continue: the checkout is on the target, and checks there would replace the record that proves the merge.
Otherwise run the `command` field via Bash (`sq _checks`). It runs the commands the project configured under `checks.commands` and prints one summary; allow as much time as the project's test suite needs.
If the command exits 1, show the failed commands with the output it printed and stop; do not run the merge. After the failure is fixed, run this step's commands again from the first: `sq _branch update`, `sq _checks`, `sq _branch merge`.

### summary
Generate a summary of the current session following the `resolved_instructions`.

- If `model_switch` is present, note the recommended model — like dispatch, this cannot be automated, and is not waited for.
- If `emit` includes `clipboard`: pipe the summary to the system clipboard via Bash using a heredoc (try `pbcopy`, then `xclip -selection clipboard`, then `wl-copy` — warn if none available). Confirm the character count to the user.
- If `emit` includes `rotate`: note to the user that session rotation cannot be automated in prompt-only mode. Suggest they start a new Claude Code session and paste in the summary to seed context if needed.

**Always write the summary to the conventional file path** via Bash, regardless of `emit` contents:

```bash
SUMM_DIR=~/.config/squadron/runs/summaries
PIPELINE_NAME=<pipeline name from step JSON>
PROJECT_NAME=$(cf status --json 2>/dev/null | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('project','unknown'))" 2>/dev/null || echo "unknown")
mkdir -p "$SUMM_DIR"
cat << '__SQ_END__' > "$SUMM_DIR/${PROJECT_NAME}-${PIPELINE_NAME}.md"
SUMMARY_TEXT
__SQ_END__
```

Replace `PIPELINE_NAME` with the `step_name` or pipeline identifier from the run JSON, and `SUMMARY_TEXT` with the generated summary. This file enables `/sq:summary --restore` to seed context in a new session without a run-id.

Do not attempt to start a new session — present the summary as text only.

### devlog
Execute the work described in `instruction` — write a DEVLOG entry capturing the pipeline run state.

---

## After Each Step

After completing all actions in a step, mark it done:

```bash
sq run --step-done <run-id>
```

If the step included a review action, include the verdict:

```bash
sq run --step-done <run-id> --verdict <PASS|CONCERNS|FAIL>
```

---

## Get Next Step

After marking a step done, request the next step:

```bash
sq run --prompt-only --next --resume <run-id>
```

Parse the JSON output:
- If it contains `step_name` and `actions`, loop back to the Main Loop.
- If it contains `"status": "completed"`, the pipeline is done — proceed to Completion.

---

## Error Handling

- If `sq run --prompt-only` fails on initialization: show the error and stop.
- If `sq run --step-done` fails: show the error but don't lose progress. The run state is preserved and can be resumed.

---

## Completion

When the pipeline returns `"status": "completed"`, provide a brief summary:
- Steps completed and their verdicts
- Artifacts created (design files, task files, review files)
- Commits made during the pipeline
- Any unresolved concerns or deferred items

Run `sq run --status <run-id>` for a final state summary if needed.
