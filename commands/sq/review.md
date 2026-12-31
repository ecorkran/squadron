Reviews a design, task plan, code change or pull request and returns a verdict with findings.

Run a review using squadron.

## Input parsing

The first word of `$ARGUMENTS` is the subcommand. The remainder is passed to the CLI unchanged.

Valid subcommands: `code`, `slice`, `tasks`, `arch`, `pr`

If the subcommand is missing or unrecognized, show the usage below and stop.

**Usage:**
```
/sq:review code [NUMBER | FLAGS]     — code review
/sq:review slice [NUMBER | FLAGS]    — slice design review
/sq:review tasks [NUMBER | FLAGS]    — task plan review
/sq:review arch [NUMBER | FLAGS]     — architecture review
/sq:review pr [TARGET | FLAGS]       — pull request review
/sq:review {code|slice|tasks} NUMBER --max N [--revise-model MODEL]  — review, then revise until it passes
```

---

## Revise loop: `--max`

`code`, `slice` and `tasks` accept `--max N` and `--revise-model MODEL`. Pass them through to `sq review` unchanged:

`sq review {kind} {number} --max {N} [--model REVIEWER] [--effort LEVEL] [--revise-model REVISER] -v`

The CLI runs one review, then up to N rounds of revise-and-review using the loop of the matching pipeline (P4 for `slice`, P5 for `tasks`, P6 for `code`). It revises the existing artifact in place, commits each round, and stops early when the review passes. It prints one line per round and a final `final: VERDICT after N rounds` line.

- `--model` is the reviewer. `--revise-model` is the reviser and is only valid with `--max`; without it the pipeline's own model is used. `--effort` is the reviewer's reasoning effort in every round; the reviser keeps its own.
- `--max` needs a slice **number**, not a file path.
- Only `--model`, `--effort`, `--revise-model`, `--cwd` and `-v`/`-vv` may be combined with `--max`. Any other flag (for example `--json` or `--no-save`) is refused with an error naming it, and nothing runs.
- `code` must run on the slice's branch with a clean working tree; otherwise it is refused.
- Exit codes: `0` for PASS, CONCERNS, or a loop that ran out of rounds but was accepted; `2` for FAIL or a loop that ran out of rounds unaccepted; `1` for a failed run, save, or round commit.

Show the per-round lines and the final verdict. If the verdict is FAIL or CONCERNS, highlight the key findings.

---

## In the background: `--background`

Every subcommand accepts `--background`. Pass it only when the user asks for it, and not with `--max`, `--revise-model` or `--no-save`: those are refused. The review goes on when this session ends, and `sq review` prints a JSON object instead of a review:

- `started` is `false`: show `failure.message` and stop.
- `started` is `true`: tell the user the `run_id`. Then run `sq runs wait {run_id} --json`, and show the verdict and the file from `reviews`, or `failure.message` when `outcome` is `failed`. An `orphaned` review is started again, not resumed.

---

## Subcommand: code

Run a code review using squadron.

If the remainder of `$ARGUMENTS` (after stripping the leading `code` word) starts with a number (e.g., `191`, `118`), treat it as a **slice number shorthand**. Otherwise, pass the remainder directly to `sq review code`.

### Slice number shorthand

When the remainder is a bare number:

`sq review code {number} -v`

The CLI automatically:
- Resolves the slice context via `cf list slices --json`
- Defaults to `--diff main` when invoked with a number
- Saves the review to `project-documents/user/reviews/{nnn}-review.code.{slice-name}.md` with YAML frontmatter

Additional flags:
- `--json`: output and save as JSON instead of markdown
- `--no-save`: suppress the review file save
- `--effort LEVEL`: reasoning effort of this review
- `-v`/`-vv`: verbosity level

Show the review results. If the verdict is FAIL or CONCERNS, highlight the key findings.

### Full flag invocation

When the remainder contains flags (not a bare number), run:

`sq review code {remainder}`

Optional flags:
- `--cwd DIR`: project directory to review
- `--files PATTERN`: glob pattern to scope the review
- `--diff REF`: git ref to diff against (reviews changed files)
- `--commit SHA`: review only the changes one commit introduced (short SHA is fine; cannot combine with `--diff`)
- `--rules PATH`: path to additional rules file
- `--rules-dir DIR`: rules directory override
- `--no-rules`: suppress all rule injection
- `--model MODEL`: model override — accepts aliases (e.g., `opus`, `sol`) or full model IDs. Aliases automatically set the correct profile. Run `sq models list` for available aliases.
- `--effort LEVEL`: reasoning effort of this review (`none`, `low`, `medium`, `high`, `xhigh`), in place of the one the model's alias sets; with a recipe, every reviewer's. A level the model does not take is refused.
- `--profile PROFILE`: provider profile (e.g., `openrouter`, `openai`, `local`, `sdk`). Resolved from model alias when omitted, defaults to `sdk`.

For non-SDK providers, file contents and git diffs are automatically injected into the prompt so models can review actual content.
- `-v`/`-vv`: verbosity level
- `--json`, `--no-save`

Example: `sq review code --diff main` or `sq review code --files "src/**/*.py"`

Show the review results. If the verdict is FAIL or CONCERNS, highlight the key findings.

---

## Subcommand: slice

Run a slice design review using squadron.

If the remainder of `$ARGUMENTS` (after stripping the leading `slice` word) starts with a number (e.g., `191`, `118`), treat it as a **slice number shorthand** and perform a holistic review. Otherwise, pass the remainder directly to `sq review slice`.

### Slice number shorthand (holistic review)

When the remainder is a bare number:

`sq review slice {number} -v`

The CLI automatically:
- Resolves the slice design file via `cf list slices --json`
- Resolves the architecture document via `cf get --json`
- Runs a holistic review: slice design vs. architecture doc + slice plan entry
- Saves the review to `project-documents/user/reviews/{nnn}-review.slice.{slice-name}.md` with YAML frontmatter

This is a **holistic review** answering: "does this slice design effectively cover what it's supposed to?" It checks against both the architecture document and the slice plan entry.

Additional flags:
- `--json`: output and save as JSON instead of markdown
- `--no-save`: suppress the review file save
- `--effort LEVEL`: reasoning effort of this review
- `-v`/`-vv`: verbosity level

Show the review results. If the verdict is FAIL or CONCERNS, highlight the key findings.

### Full path invocation

When the remainder contains paths (not a bare number), run:

`sq review slice {remainder}`

Required arguments:
- Positional: path to the document to review
- `--against PATH`: architecture or context document to review against

Optional: `--cwd DIR`, `--model MODEL`, `--effort LEVEL`, `--profile PROFILE`, `-v`/`-vv` for verbosity, `--json`, `--no-save`.

The `--model` flag accepts aliases (e.g., `opus`, `sonnet`, `sol`) or full model IDs. Aliases automatically set the correct profile. Run `sq models list` to see available aliases. Users can add custom aliases in `~/.config/squadron/models.toml`.

The `--effort` flag sets the reasoning effort of this review (`none`, `low`, `medium`, `high`, `xhigh`) in place of the one the model's alias sets. A level the model does not take is refused.

The `--profile` flag routes the review through a specific provider (e.g., `openrouter`, `openai`, `local`, `sdk`). When omitted, the profile is resolved from the model alias or defaults to `sdk`.

Example: `sq review slice slices/105-slice.md --against architecture/100-arch.md`

Show the review results. If the verdict is FAIL or CONCERNS, highlight the key findings.

---

## Subcommand: tasks

Run a task plan review using squadron.

If the remainder of `$ARGUMENTS` (after stripping the leading `tasks` word) starts with a number (e.g., `191`, `118`), treat it as a **slice number shorthand**. Otherwise, pass the remainder directly to `sq review tasks`.

### Slice number shorthand

When the remainder is a bare number:

`sq review tasks {number} -v`

The CLI automatically:
- Resolves the task file and slice design via `cf list slices --json` / `cf list tasks --json`
- Runs the review
- Saves the review to `project-documents/user/reviews/{nnn}-review.tasks.{slice-name}.md` with YAML frontmatter

Additional flags:
- `--json`: output and save as JSON instead of markdown
- `--no-save`: suppress the review file save
- `--effort LEVEL`: reasoning effort of this review
- `-v`/`-vv`: verbosity level

Show the review results. If the verdict is FAIL or CONCERNS, highlight the key findings.

### Full path invocation

When the remainder contains paths (not a bare number), run:

`sq review tasks {remainder}`

Required arguments:
- Positional: path to the task breakdown file
- `--against PATH`: parent slice design to review against

Optional: `--cwd DIR`, `--model MODEL`, `--effort LEVEL`, `--profile PROFILE`, `-v`/`-vv` for verbosity, `--json`, `--no-save`.

The `--model` flag accepts aliases (e.g., `opus`, `sonnet`, `sol`) or full model IDs. Aliases automatically set the correct profile. Run `sq models list` to see available aliases. Users can add custom aliases in `~/.config/squadron/models.toml`.

The `--effort` flag sets the reasoning effort of this review (`none`, `low`, `medium`, `high`, `xhigh`) in place of the one the model's alias sets. A level the model does not take is refused.

The `--profile` flag routes the review through a specific provider (e.g., `openrouter`, `openai`, `local`, `sdk`). When omitted, the profile is resolved from the model alias or defaults to `sdk`.

Example: `sq review tasks tasks/105-tasks.md --against slices/105-slice.md`

Show the review results. If the verdict is FAIL or CONCERNS, highlight the key findings.

---

## Subcommand: arch

Run an architecture document review using squadron.

If the remainder of `$ARGUMENTS` (after stripping the leading `arch` word) starts with a number (e.g., `140`), treat it as an **initiative index shorthand**. Otherwise, pass the remainder directly to `sq review arch`.

### Initiative index shorthand

When the remainder is a bare number:

`sq review arch {number} -v`

The CLI resolves the architecture document by initiative index and saves the review to `project-documents/user/reviews/{nnn}-review.arch.{initiative-name}.md` with YAML frontmatter.

Additional flags:
- `--json`: output and save as JSON instead of markdown
- `--no-save`: suppress the review file save
- `--effort LEVEL`: reasoning effort of this review
- `-v`/`-vv`: verbosity level

Show the review results. If the verdict is FAIL or CONCERNS, highlight the key findings.

### Full path invocation

When the remainder contains a path (not a bare number), run:

`sq review arch {remainder}`

Required arguments:
- Positional: path to the architecture document to review

Optional flags:
- `--cwd DIR`: working directory override
- `--model MODEL`: model override (e.g., `opus`, `sonnet`) or full model ID
- `--effort LEVEL`: reasoning effort of this review (`none`, `low`, `medium`, `high`, `xhigh`), in place of the one the model's alias sets; with a recipe, every reviewer's. A level the model does not take is refused.
- `--profile PROFILE`: provider profile (e.g., `openrouter`, `openai`, `local`, `sdk`)
- `-v`/`-vv`: verbosity level
- `--json`: output and save as JSON instead of markdown
- `--no-save`: suppress review file save
- `--rules-dir DIR`: rules directory override

Note: `sq review arch` does not support `--against`. The review is self-contained against the architecture document itself.

Example: `sq review arch project-documents/user/architecture/140-slices.pipeline-foundation.md`

Show the review results. If the verdict is FAIL or CONCERNS, highlight the key findings.

---

## Subcommand: pr

Review a pull request's code over its fetched merge-base range.

Pass the remainder of `$ARGUMENTS` (after stripping the leading `pr` word) directly to:

`sq review pr {remainder}`

Unlike `code`/`slice`/`tasks`/`arch`, there is **no number shorthand and nothing is appended**.
A bare number is already a complete pull-request target (`sq review pr 116`), so there is no
shorthand to expand — and appending a flag such as `-v` would be a difference between this
transport and the CLI itself. An absent remainder is valid and passes through as absent:
`sq review pr` with no target reviews the current branch's pull request.

Optional arguments:
- Positional: pull request to review — a number, `owner/repo#number`, `repo#number`, a
  pull-request URL, or a branch. Omit to use the current branch.

Optional flags:
- `--cwd TEXT`: repository to resolve against
- `--rules PATH`: path to additional rules file
- `--rules-dir DIR`: rules directory override
- `--no-rules`: suppress all rule injection
- `--model TEXT`: model override (e.g. `opus`, `sonnet`)
- `--effort LEVEL`: reasoning effort of this review (`none`, `low`, `medium`, `high`, `xhigh`), in
  place of the one the model's alias sets; with a recipe, every reviewer's. A level the model does
  not take is refused. Not with `--from`
- `--no-tools`: run this review without tools, even if the template declares them
- `--profile TEXT`: provider profile (e.g. `openrouter`, `openai`, `local`, `sdk`)
- `--verbose`/`-v`/`-vv`: verbosity level
- `--output TEXT`: output format — `terminal`, `json`, `file` (default: `terminal`)
- `--output-path TEXT`: file path for `--output file` (a JSON dump, not the review artifact)
- `--reviews-dir DIR`: directory for the saved review artifact. Overrides the project's reviews
  directory and `review.external_reviews_dir`. Distinct from `--output-path`. The CLI prints the
  chosen location and its source.
- `--json`: output and save as JSON instead of markdown
- `--no-save`: suppress review file save
- `--post`: post the review to the pull request as one comment
- `--inline`: with `--post`, also open each placeable `concern`/`fail` finding as a review thread
  on its line (requires `--post`)
- `--judge`: have a second model sort each `concern`/`fail` finding into block, fix, skip or
  drop, reading the code. It prints the sort and saves it beside the review; with `--post`, the
  sorted review is what is posted
- `--judge-model ALIAS`: the model alias that sorts, in place of the built-in one (requires
  `--judge`; a recipe is refused)
- `--dry-run`: print the comment that `--post` would write, without writing it (requires
  `--post`)
- `--from FILE`: use the review saved by `sq review pr --json` instead of running one (requires
  `--post` or `--judge`; no review runs and the file is not changed)
- `--drop IDS`: with `--from`, finding ids to leave out, comma-separated or
  repeated (requires `--from`)
- `--background`: start the review in a process of its own, print a JSON object about the start, and
  return. The pull request must be named. Not with `--no-save`, `--from`, `--drop` or `--dry-run`

`--post` writes to the host. Rules for running it from a session:
- **Pass `--post` only when the operator typed it.** Never suggest adding it after a review, and
  never re-run a finished review with it.
- **On a non-zero exit from `--post`, show the output.** Do not re-run the review to retry the
  post: a re-run is a second paid review.
- **Pass `--inline`, `--judge`, `--judge-model`, `--from` and `--drop` only when the operator
  typed them.** `--inline` writes review threads to the pull request. A post that failed after the
  summary was written leaves the summary there: show the output, and do not retry it.
- **`--from` posts or sorts a review already saved by `--json`.** It runs no review.
- **`--judge` gives each finding one of four answers,** printed on stderr with a reason. `BLOCK`:
  fix before the merge. `FIX`: worth fixing, does not hold the merge. `SKIP`: true, not worth
  anyone's time. `DROP`: wrong. `UNDECIDED` means the judge gave none: treat it as `FIX`.
- **A sort without `--post` is for you and the operator.** Show the findings by answer, `BLOCK`
  first, and the `Verdict:` line, which counts in place of the review's own verdict. Do not post it.
  When the operator asks for fixes, fix the `BLOCK` and `FIX` findings, and leave `SKIP` and `DROP`
  alone unless they name one.
- **A failed judge posts nothing.** A review saved with `--json` is retried with the command the
  output names, with no second review; a markdown review can only be retried by a new review.
  Run either only when the operator asks for it.

Example: `sq review pr 116 --model glm53 --post`

Show the review results. If the verdict is FAIL or CONCERNS, highlight the key findings.
