---
docType: changelog
scope: project-wide
---

# Changelog

All notable changes to Squadron will be documented in this file.  This file should contain concise entries from user point of view and should answer the following questions:
* What can I do now that I couldn't do before?
* What specific bugs, if any, are fixed?
* Were any features removed?

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.26.19] - 20270102

### Fixed
- A dispatch or review that was skipped because there was nothing to do, as in the first round of a clean merge, no longer counts as a real one. `sq stats` shows it as `skipped` and does not report it as having no usage recorded, `sq runs wait --json` leaves it out of `reviews`, the producer report leaves out a phase that kept its existing document, and a batch report no longer loses the unsaved parts of the review before the skipped one (#476).
- `sq runs list` no longer fails for every run when the pipeline file of one paused or failed `--producer-only` run now has an unknown step type. That run is listed as having a changed pipeline, and `--resume` names the step instead of ending in a traceback (#475).
- `sq run --resume <run-id> --flagged` and `--item` work for a batch run started with `--until` on a pipeline with a second `each` step after it. The command was offered and then refused (#475).
- Resuming a batch item keeps the run's `--until`, `--max-cost` and `--io-dir`. They were dropped, so the item's rerun went on into later steps and had no cost cap. A `--max-cost` or `--io-dir` given with `--item` or `--flagged` replaces the run's; both were refused as reserved (#475).
- A `compact` before the first step with an `effort:` no longer makes `sq run` refuse the pipeline. A compact takes no `effort:`, so there was nothing to change. The session now opens at the level of the first dispatch or summary in it (#477).
- `sq run` refuses a `summary` without a model that another step's `effort:` would change, also when the pipeline's model is a pool of models that do not run on Claude. It was let through and ran at the other step's level (#477).
- `sq run --resume <run-id> --flagged` keeps to the cost cap for the whole command. Each item it retried started again at $0, and an item stopped by the cap was followed by the next one, so ten items could spend ten times the cap. It now stops once the cap is reached and names the items it did not retry (#488).

### Removed
- The step key `step_model`. It was accepted and never used: the step ran on the next model in line. A pipeline that has it is now refused with a message that says to use `model:`, or `review.model` for the step's review. The undocumented param of that name (`-p step_model=...`), which did choose a model, is refused too: use `--model` (#481).

## [0.26.18] - 20261231

### Fixed
- A review that saw too little of the diff can no longer end as PASS once its findings are set aside. `sq review pr --judge`, `--drop` and a recipe that lets only some categories set the verdict, the default code reviewer among them, all lost the finding that says so, and so did the rule that findings outside the change do not count. Such a review is now CONCERNS (#478).
- The judge of `sq review pr --judge` gets the same diff whatever your git `diff.context` and `diff.interHunkContext` are, and without the files the reviewer is not shown, such as JSON fixtures and lock files. It is told their names. When the diff is still over `review.max_total_injection_bytes` and is left out, the command says so (#478).

## [0.26.17] - 20261231

### Added
- `/sq:overview` (Codex: `$sq-overview`) writes an overview of your project for clients, managers and colleagues from its initiative plan or slice plans, and its concept if there is one. What those documents do not say is marked as a gap, not filled in. It needs no knowledge graph or plugin. To get it in an existing install, run `sq install-commands`, or `sq install-commands --ide codex` for Codex (#247).

### Fixed
- `sq run` no longer offers to resume a paused run of another checkout. Answering yes ran the rest of its steps on the files of the checkout you were in. A run you do resume this way continues in the directory it started in, as with `--resume` (#474).
- A pipeline step that names no model now runs on the next model in line: the `model` param, `-m`, the pipeline's `model:`, and for a review its default reviewer. A `review`, `design`, `tasks`, `implement` or `fix` step, or a `review:` without a model, failed with "unknown model alias 'None'" although the pipeline was reported valid (#473).
- `sq review outcome set` and the MCP tool `record_finding_outcome` now refuse a finding that the review file no longer has. A review that passed, or one run outside a pipeline, replaces the file without opening an outcome record, so the outcome was written on the earlier review. `sq review outcome show` prints a warning for such a file (#417).

## [0.26.16] - 20261230

### Added
- `--effort LEVEL` on `sq review slice`, `tasks`, `arch`, `code` and `pr` sets the reasoning effort of one review (`none`, `low`, `medium`, `high`, `xhigh`) in place of the one the model's alias sets. With a recipe, the default code reviewer included, it applies to every reviewer; with `--max`, to the reviewer in every round (#357).
- An `effort:` key on the `dispatch`, `design`, `tasks`, `implement`, `fix`, `review` and `summary` steps of a pipeline, and in a step's `review:` block, does the same for one step. It can be a param, so `-p effort=low` sets it for one run (#357).
- `effort_levels` in `models.toml` lists the levels a model takes, and the built-in aliases have it. A level the model does not take, or one for a model with no list, is refused before any model call instead of being changed quietly by the provider. So is a level that would change another step in the same Claude session (#357).

### Changed
- Architecture reviews now walk the design as the person who runs it, as slice reviews already do: how each state ends, what happens when a cap or timeout is reached, what is written where and what removes it, and whether anything waits on a person or on real use (#318).

### Fixed
- A pipeline step that names no model is now checked before the run on the pipeline's `model` param, which is what it runs on. Such a pipeline was refused with "has no model at any cascade level", or checked on the pipeline's own `model:` instead. Pipelines that name a model on each step were not affected.
- `sq review pr` now reports a worktree creation error with the cause when `git worktree add` or `ps` times out or cannot be run, instead of crashing with a traceback. Cleaning up old review worktrees no longer stops the review when one of them cannot be checked (#350).
- `sq replay` no longer counts a run that paused on a conflict with the parent document as a failure of the model under test. It gets its own outcome, `parent_conflict`, left out of the failed and accepted counts and named under the `sq replay report` table (#409). Replays recorded before this keep their old outcome.

### Documentation
- A one-page printable cheat sheet, `docs/CHEATSHEET.html`, linked from the README. Thanks to Jake (@Jake-clarios) for writing it (#251).

## [0.26.15] - 20261230

### Fixed
- `sq review pr --post --inline` and `sq pr create` work with a GitHub App's installation token in `GH_TOKEN`, so a review can be posted as the app. A second run updates the app's own summary and does not repeat its threads. With a token in `GH_TOKEN` or `GITHUB_TOKEN`, repositories on a `ghe.com` host are recognized without a `gh auth login` (#459).
- `sq pipelines list` showed the built-in pipeline when your own file of the same name was broken, although `sq run` would load your file and fail. That pipeline is now left off the list, and the warning names the broken file (#428).

## [0.26.14] - 20261229

### Fixed
- After a task breakdown was split into a different number of files, the old reviews stayed beside the new ones and could still count against the slice or for it. A tasks review that covers the whole breakdown now moves them to `reviews/archive/` once every part is saved (#421, #351).
- `sq pr create` read only the first file of a split task breakdown, and reported the first part's review verdict. It now reads every task file and reports the worst part's verdict (#422).
- `sq metrology sample <index> --type tasks` on a split review now says to pass the path of one of its files (#361, #423).
- When a design or task review loop combined its commits into one, a commit you made while one of its agents was working could be folded in and its message lost. The loop now leaves its commits as they are when one of them touches neither its document nor that document's review (#375).
- The `cf_build_context` tool given to non-Claude models could return another phase's prompt: overriding the phase kept the project's stored instruction, which is what selects the prompt. A phase override now selects that phase's prompt, and the tool no longer describes `instruction` as free text.

## [0.26.13] - 20261229

### Fixed
- `sq review pr` refused a pull request with no source files, such as one that only changes a CI workflow or a dependency pin. It now reviews the config files (`*.yml`, `*.yaml`, `*.toml`, `*.json`) of such a pull request. One that changes only documents, lockfiles or images is still refused.

## [0.26.12] - 20261229

### Fixed
- When an `implement` step failed or was killed with work uncommitted, the rerun's agent was not told about it and could redo or discard it. An `implement` step that starts on a working tree with uncommitted changes now tells its agent to check them against the task file and continue from them (#399).

## [0.26.11] - 20261229

### Added
- A pipeline merges a slice only when its code is the code that was reviewed and your project's own checks passed on it. List the commands under `checks.commands` in the project's `.squadron.toml` and commit the file; `checks.timeout_s` (1800) bounds each one. A project without commands still merges, with a warning. See [docs/PIPELINES.md](docs/PIPELINES.md#checks).
- `P6`, `P56`, `P456`, `implement` and `implement-plan` get what a merge lacks before they give up: they bring the target in, run the checks, review only the code no review has read, and send failed checks and findings to a fix. `merge-attempts` (3) limits the rounds. When they run out the target is unchanged, and the run pauses or the batch item is flagged. See [docs/PIPELINES.md](docs/PIPELINES.md#the-merge-loop).
- The merge commit says what it was based on: the review's verdict, how many checks passed, and the code each one saw.
- For your own pipelines: a `checks` step, `branch: { op: update }`, `round_scope: unreviewed` on a review, `feedback: merge` on a dispatch, and `when` on a `loop`.
- Agents and scripts can see why the checks hold a merge: `sq runs wait --json` and the MCP server's `check_run` have a `checks` key with each command's result and the output of a failed one. `/sq:monitor` acts on it, `sq doctor -v` says whether the project has checks, and `/sq:onboard` offers to set them up. How to set them up: [docs/PIPELINES.md](docs/PIPELINES.md#setting-up-the-checks).

### Changed
- **Breaking for a custom pipeline that merges:** `branch: { op: merge }` needs `accept`, the lowest review verdict it takes, and the pipeline does not load without it. The merge is refused unless a `checks` step and a code review came before it. Copy the loop from [docs/PIPELINES.md](docs/PIPELINES.md#the-merge-loop).
- `sq run --resume <id> --decision accept` on a loop that waits on `action.success` accepts its review and runs the round it stopped at. It ended the loop without doing the actions. An accepted review does not cover failed checks.
- A repeated review of a slice's code shows the reviewer a config or data file (`*.toml`, `*.yaml`, `*.json` and others) that changed since the last review. Those types are still left out of a slice's first review.
- When such a loop runs out of rounds, its error names the action that failed and why, not a review verdict.
- **If you develop squadron:** this repository now commits its `.squadron.toml`. If your clone has its own untracked one, move it away before you pull, or git refuses the update.

### Security
- `sq run fix` no longer gives its agent issue text written by people outside the project. It refuses an issue opened by someone who is not an owner, member or collaborator, and leaves such people's comments out. Add `-p outside-text=use` to include them after you have read them. The run also lists the paths a fix committed. See [docs/PIPELINES.md](docs/PIPELINES.md#fix) (#328).

### Fixed
- A design, task or architecture file written with frontmatter that does not parse no longer fails the run straight away: the agent is sent the parser's error once to correct it. If the run still fails, the message says what is wrong and on which line (#442).

## [0.26.10] - 20261227

### Security
- `sq review pr` does not fetch submodules for a pull request from a fork. They were fetched with your git credentials, so a private one could be quoted in a public review. See [docs/COMMANDS.md](docs/COMMANDS.md#review-pr).

### Added
- `pipeline.on_pause_kinds` lists the kinds of pause that `pipeline.on_pause_command` answers, `agent_question` by default. `checkpoint.has_pause_command` is true only for those, and `/sq:monitor` now leaves every one of them alone, not only questions. If your command answers other kinds, list them. The flag was true for every pause, so an agent could leave a pause to a command that skipped it. See [docs/PIPELINES.md](docs/PIPELINES.md#starting-a-command-when-a-run-pauses) (#451).

### Changed
- `sq review pr --post` on someone else's pull request says that the review is not an approval, and heads a PASS with "no blocking findings". The hidden marker still carries `verdict=PASS`. Your own pull requests are posted as before.

### Fixed
- `sq review` and `sq pr` work in a repository that does not have the folder your `cwd` setting names, such as `./project-documents/user`. They stopped with a traceback. A `--cwd` that does not exist, or a `cwd` setting that points outside the current directory and does not exist, is now a one-line error (#449).

## [0.26.9] - 20261227

### Security
- Update before you review pull requests from people you do not trust. With 0.26.8 or older, do not review them with a Codex model at all, and do not use `--post` with a Claude one.
- A Codex reviewer ignores the reviewed checkout's own `.codex` folder. In a repository Codex trusts, a pull request could use it to run a program on your machine. The reviewer also no longer has your MCP servers, apps, plugins or web access.
- A Claude or Codex reviewer reads only the checkout it reviews. It could read any file you can, so a pull request could ask it for a private one and `sq review pr --post` would publish the answer. Reviewers on other providers were already limited. See [docs/COMMANDS.md](docs/COMMANDS.md#review-pr).

## [0.26.8] - 20261227

### Added
- A Claude agent that squadron starts can stop only processes it started itself, on macOS and on Linux 6.12 or later. A `pkill` that matches too much can no longer close your editor or stop another run. These agents cannot use `sudo`. Elsewhere, Windows included, one warning says it is not enforced. Turn it off with `sq config set agent.confine_signals false`. See [docs/PIPELINES.md](docs/PIPELINES.md#which-processes-an-agent-can-stop).

### Changed
- squadron runs on current `typer`: 0.29.2 or later, with no upper limit. It needed one below 0.26, so it could not be installed beside a program that uses a newer one.

### Fixed
- `/sq:monitor` and `$sq-monitor` no longer answer an agent's question that the command in `pipeline.on_pause_command` handles; both could answer it. They wait for that command, tell you when the question is left to you, and keep watching. Without such a command nothing changes.

## [0.26.7] - 20261227

### Added
- New recipe `sonnet-ember` for reviewing large or risky code changes: `sq review code --model sonnet-ember` adds `muse-ember` as a second reviewer to the default one. It needs `OPENROUTER_API_KEY`. No default changed. See [docs/PIPELINES.md](docs/PIPELINES.md#recipe-reviews).
- `sq review pr --judge` works without `--post`: it prints and saves the sorted findings and writes nothing to the pull request. `--from FILE --judge` does the same for a saved review.
- `--judge-model ALIAS` picks the judge for one run. Without it the judge is `sonnet`, so `--judge` needs no setup.

### Changed
- `sq review pr --judge` sorts the findings where it used to keep or drop them. Each `concern` and `fail` finding is Block (fix before the merge), Fix (worth fixing, does not hold the merge), Skip (one line in the summary, no thread) or Drop (not posted). Only a Block makes the verdict FAIL, and each thread says whether it blocks. The judge record file has `answer` where it had `verdict` for each finding, and the sorted verdict. See [docs/COMMANDS.md](docs/COMMANDS.md#review-pr).
- `sq config unset` also removes a key squadron does not know, when it is in the file.

### Removed
- The config key `review.pr_judge_model`; use `--judge-model`. A config file that still has it gives a warning, and the default judge runs. Remove it with `sq config unset review.pr_judge_model` (add `--project` for the project's file).

### Fixed
- `sq review pr --post --from FILE --drop` no longer posts PASS for a review that did not finish. It posts FAIL while a concern or fail finding is left, otherwise UNKNOWN (#424).

## [0.26.6] - 20261226

### Changed
- Commands that read pipelines, recipes or review templates start faster: those files are read with a faster YAML parser.

## [0.26.5] - 20261226

### Added
- `sq review slice`, `tasks`, `arch`, `code` and `pr` take `--background`. The review goes on when the window or session that started it ends, and the command prints a JSON object with its id, or why it did not start. A review that would only be shown in the terminal is saved. `/sq:review` and `$sq-review` pass the option on. See [docs/COMMANDS.md](docs/COMMANDS.md#review---background).
- `sq runs wait` takes the id of a background review, and `sq runs list` and `sq runs prune` take `--kind run|review|all`. The default is `run`, so both do what they did.
- `sq runs wait --json`, each entry of `sq runs list --json` and the document of `sq run --background` have a new key `review`, which is `null` for a run.
- `sq-mcp`, an MCP server that is installed with squadron. An agent in Claude Code, Codex or Cursor can list pipelines, start and resume runs, start a review (`start_review`), follow both, read reviews, record what was done with a finding, and see what was spent, without a shell. Runs and reviews go on when the session ends. Setup and tools: [docs/MCP.md](docs/MCP.md).
- `sq review show FILE` prints a saved review. With `--json` it prints the verdict, the findings with what was done about each, and the text. See [docs/COMMANDS.md](docs/COMMANDS.md#review-show).
- `sq review outcome set --json` prints the finding as recorded.

### Fixed
- `P56` and `P456` no longer fail at the compact step with `Model 'opus-high' not found`. The step passed the alias to Claude instead of the model it stands for. When the run's model is not a Claude model, the session's own model writes the summary (#433).
- An outcome recorded with `sq review outcome set` while a pipeline writes its reviser's answers is no longer lost.
- `sq run --background` works in a new install. It crashed with `There is no active click context`, because `typer` 0.26 and later no longer use the `click` package; squadron now installs an older `typer`. The checks of the options given with `sq review --max` and `sq review pr --from` were wrong too.

## [0.26.4] - 20261225

### Changed
- The `mcp` library must be 2.3 or newer; 1.x is no longer supported.

### Fixed
- The Context Forge tools that squadron gives to API models (`cf_build_context` and the others) work with `mcp` 2.x, which a new install gets. Every successful call came back as an error (#74).

## [0.26.3] - 20261225

### Added
- The `claude-code-review` recipe has Claude Code's own `/code-review` do a code review, with its findings in squadron's review file and revise loop. Name it with `--model claude-code-review` on `sq review code` or `sq review pr`, or `-p review-model=claude-code-review` on a pipeline run (`code-review-model` on `P56` and `P456`). It needs a Claude login. No default changed.
- Recipes take a reviewer option `command: code-review`, so a recipe of your own can run `/code-review` on another model or beside a second reviewer. No shipped pipeline uses it by default. What it refuses and what gates: [docs/PIPELINES.md](docs/PIPELINES.md#claude-codes-code-review-as-a-reviewer).
- `sq overview` prints a page that tells an AI agent what squadron does, which command to use when, and when not to use it. The same page is [docs/AGENT-OVERVIEW.md](docs/AGENT-OVERVIEW.md), and `sq --help` points to it.
- `sq runs wait --json` and `sq runs list --json` say how a run can be continued. `resume_options` lists each way with its command, and `unfinished_pause` holds the question a failed or killed resume still has to answer. The end of `sq run` prints the same commands, so an exhausted loop now also shows that its last result can be accepted. See [docs/COMMANDS.md](docs/COMMANDS.md#runs-wait).
- In the same JSON, `checkpoint.message` has the text of what blocks a paused run, such as its `BLOCKED:` line, and `checkpoint.has_pause_command` says whether the pause starts `pipeline.on_pause_command`. `kind` and `untrusted_text` are new too; the second names the keys whose text comes from a model, a document or a provider.
- `sq runs list --project DIR` lists only the runs of one checkout, and each JSON entry has the run's `project_root`.
- `sq pipelines list --json` and `sq pipelines show NAME --json` print each pipeline's description, source and parameters. `--cwd DIR` finds the project pipelines of another directory.
- `sq run ... --background` starts a pipeline in a process of its own and returns with one JSON object: the run's id, its log and its process, or the cause when it did not start. The run goes on after the window or session is closed. `sq run --resume <run-id> --background` continues a run the same way. macOS and Linux. See [docs/COMMANDS.md](docs/COMMANDS.md#run---background).
- A background start is refused while a run of the same pipeline with the same parameters is paused in the checkout. `--new` starts it anyway. It is also refused when a step has no credential for its model, before any work is done.
- `sq runs wait --json` and `sq runs list --json` have `log_path`, the log of a background run. `sq runs prune` removes the log with the run.

### Changed
- Each `/sq:` command and Codex skill now opens with a sentence on what it does, so the command list in Claude Code and Codex says what each one is for. Installed copies get the new text with `sq install-commands`, and Codex skills with `sq install-commands --ide codex`.
- A command set as `pipeline.on_pause_command` after a run has already paused is no longer started for that pause.

### Fixed
- `sq runs wait`, `sq runs list` and `sq runs prune` find a project's own pipeline from any directory, by looking where the run started. `checkpoint.max_rounds` is no longer `null` there and the listing no longer says `<pipeline unavailable>`. A default `sq runs prune` from another directory no longer removes such finished runs. No other existing JSON value changes.
- When two `sq run --resume` of the same run start at the same moment, only one gets it. The other exits 1 with the message for a run in progress. Before, both could run.
- `sq auth status` and `sq doctor` accept a model server on localhost without an API key, as the runs already did.
- When a new run loses its session, the message names the run's id instead of `unknown`.
- `sq run --resume <run-id> --model <alias>` runs the remaining steps on that model. Steps that take the pipeline's `model` parameter, as in `P6` and most shipped pipelines, kept the old model without saying so. The run keeps the new model for later resumes (#429).
- `sq pipelines list` skips a pipeline file that is not UTF-8 with a warning, like any other broken file, instead of crashing.

## [0.26.2] - 20261224

### Added
- `sq review pr --post --judge` has a second model check each `concern` and `fail` finding against the code, and posts without the ones it drops. Set the model with `sq config set review.pr_judge_model ALIAS`. It drops some real findings along with the false ones; the measured numbers are in [docs/COMMANDS.md](docs/COMMANDS.md#review-keys).

### Changed
- `P6`, `P56`, `P456`, `implement` and `implement-plan` now write code with `opus-high` (Opus 5.6) instead of `sonnet`. Over seven finished slices judged in pairs it beat Sonnet 5.6 five times and lost once, at a list price of about $9.35 a slice instead of $5.36. Set `model: sonnet-high` for the cheaper writer.
- `P6`, `P56`, `P456`, `implement`, `implement-plan`, `fix-reviewed`, the `review` pipeline and `sq review code` now review code with `sonnet-high-behavior`: one Sonnet 5.6 review at high effort, where only findings about how the code behaves set the verdict. On 123 public pull requests Sonnet 5.6 found 87% of the known bugs against 64% for `haiku-line-pass`, in a third of the time, at a list price of about $0.31 a review instead of $0.10. Set `review-model: haiku-line-pass` (`code-review-model` on `P56` and `P456`) for the previous reviewer.
- `sq review pr` uses the same default reviewer as `sq review code`, and so do code reviews with `--files` alone, `--no-tools` or `--profile`: Sonnet 5.6 at high effort. They ran `haiku-xhigh`.
- Only `--model` changes the reviewer of `sq review code` and `sq review pr`. The config key `default_model_code` is gone (a leftover one is ignored with a warning), and `default_model` no longer applies to them.
- When a code review finding contradicts the slice design or task file, the fix step in `P6`, `P56`, `P456`, `implement` and `implement-plan` now keeps the code as planned and answers the finding `intended`.

### Fixed
- `sq pr create` on a branch with no slice describes the change from the full commit messages and the list of changed files, and no longer publishes a request for more information or `Rate limit status` lines. Old reviews without a `reviewedSha` give one warning instead of one each. (#427)
- `sq benchmark grade` reads a file that contains the `�` character instead of recording the grade as absent, and `sq benchmark report` ranks replays whose prompts differ only in the sandbox name or the date.

## [0.26.1] - 20261223

### Changed
- Slice designs are now written by `opus-high` (Opus 5.6) instead of `fable-medium` in `P4`, `P45`, `P456` and `slices-plan`. In paired judging it lost no comparison, at a lower cost per draft.
- Prices for `glm53` and `glm-flash` match OpenRouter again.

### Fixed
- `sq replay` and `sq stats` no longer count a design or task file accepted on its first review as failed when the writer then answered the review's concerns. `sq replay judge` left those drafts out.
- `sq review pr --post --inline` writes its hidden "reviewed" marker only after the review threads are posted, and the marker now records the verdict. Squadron also finds its own comments and threads when two clones spell the repository name with different capitalization. (#425)

## [0.26.0] - 20261222

### Added
- `sq review pr --post --inline` opens each concern or fail finding that sits on a line the pull request added as its own review thread, beside the summary comment. Findings it cannot place stay in the summary, and a finding that already has a thread of yours is not posted again. `--dry-run` previews the threads.
- `sq review pr --post --from FILE` posts a review saved earlier with `--json` without running a new one, and `--drop F002,F007` leaves findings out of that post. The saved JSON now also carries the pull request, the reviewed sha and each finding's description.
- The markers squadron hides in pull request comments are documented in `docs/PR-MARKERS.md`.
- `opus5`, `opus5-high`, `sonnet5` and `sonnet5-high` keep the Claude 5.5 models available for comparison.

### Changed
- `opus`, `opus-high`, `sonnet` and `sonnet-high` now resolve to Claude Opus 5.6 and Sonnet 5.6. They need `claude-agent-sdk` 0.2.204, now the minimum: the Claude Code bundled with 0.2.179 refuses both models.
- `sq benchmark recall report` and the slice-case `sq benchmark report` print the model and effort each alias was run as, in text and in `--json`.

### Fixed
- `sq benchmark recall report` no longer counts imported results for an alias that has since moved to another model. They are matched by the model, profile and effort they were run with.

## [0.25.20] - 20261222

### Added
- `sq pr create` pushes the head branch itself when it is not on the host or the host copy is behind, then opens the PR. It never pushes `main`, the base or the integration branch, and never force-pushes; a head that has diverged from the host is refused. `--dry-run` says what a real run would push and no longer refuses an unpushed branch.
- `sq runs wait --after UPDATED_AT` skips a paused or finished state you have already seen, so a wait started right after a background resume does not return the old pause. `sq runs wait --json` now carries `liveness` for a run still running.

### Changed
- `/sq:monitor` keeps a watched run going: it waits out a usage limit and resumes, fixes a failed run when a local reversible command does it, accepts a not-converging pause unless a split is advised, answers a question the agent stopped on, and resumes an orphaned run once. It holds only for the guide's five `BLOCKED` reasons; "anything outside this machine" is no longer one. A stale or unowned run that has not moved in two waits is reported instead of waited on without end.
- `/sq:run` no longer asks "Continue or abort?" at an `on-concerns` or `on-fail` checkpoint: the session evaluates the review, fixes what is real and continues. An `always` checkpoint still stops for you.
- Task and slice-design reviews now raise a finding when a step is handed to a person outside the five `BLOCKED` reasons, or when a task merges or pushes the slice branch or the target.
- A design step or task-breakdown step that writes no document but leaves a message is asked once to finish before the run pauses on it (SDK runs).
- Slice close-out checks off a finished item that leaves nothing in the diff (a test run, a walkthrough step) after verifying it, with a one-line note. Before, such an item stayed open and stopped the merge.
- `sq run review` ends `completed` on CONCERNS or FAIL instead of pausing; the review is its only step.
- A design review tags a parent conflict only when undoing it would change the slice's scope or another slice's contract. Other differences from the parent are ordinary findings the writer fixes.
- A design loop no longer pauses the first time a review reports a parent conflict. The writer gets one revise round; the run pauses as `parent_conflict` only when the next review names the same file again.

### Fixed
- A `BLOCKED:` line no longer pauses a run because it contains an ordinary word such as "push", "author", "token", "permanently" or "scope". It pauses only when it names one of the five reasons.
- The task-file merge gate no longer fails a test task or a heading that only mentions merging. It fails an item that merges or pushes the slice branch or the target.
- A fix run's `blocked` report is limited to the five reasons; an unclear issue or a choice between two fixes is decided by the agent and stated in its summary.
- Every pipeline step was told "if you cannot continue without an answer, ask; the pipeline pauses". It now says to decide and note the decision, and to end on a question only for one of the five reasons.

## [0.25.19] - 20261222

### Changed
- `/sq:onboard` is now documented as the one command that sets up any project, new or with existing code. The README, quickstart, command reference and the closing line of `sq setup` no longer tell you to run `cf init` yourself or leave you to choose between `/sq:onboard` and `/cf:onboard`.

### Fixed
- On Windows, `sq run` of a pipeline that changes files, review-and-revise loops and PR reviews with tools no longer fail with "fcntl is unavailable". The run lock and the git worktree lock now use Windows file locking there (#270, thanks @jakez-gh).
- On Windows, squadron now finds `cf` and `npm` when they are installed as npm `.cmd` files. Before, `sq run`, `/sq:run`, `sq setup`'s install step and reviews given a slice number failed with "cf is not installed or not on PATH" while `sq doctor` showed cf as present (#269, thanks @jakez-gh).
- A provider whose own dependency fails to import now reports that import error. Before, it looked the same as a provider that is not installed (#312, thanks @Jake-Brewer).
- The tech-debt audit's git checks before a run now time out instead of hanging when git does not answer (#312).
- Building summary parameters from Context Forge no longer changes the working directory of the whole process, which was unsafe with pipelines running at once (#312).
- A PR review whose scratch worktree folder cannot be created or written to now reports a worktree creation error with the cause, instead of crashing with a raw `OSError` (#363, #418, thanks @Beehtrix).

## [0.25.18] - 20261221

### Fixed
- `sq review` exits 1 when the review's verdict could not be read (UNKNOWN), on every subcommand. Before, it exited 0, so a script gating on the exit code took an unreadable review for a pass. (#360)
- The `compact.instructions` setting now works: `/sq:summary` and a pipeline's session rotation use its text in place of the `compact.template` template. Before, setting it changed nothing. (#403)
- `sq run --validate` now checks model aliases and review templates named inside an `each` or `loop` body. Before, a typo in `slices-plan` or `tasks-plan` validated clean and failed only when the step ran. (#414)
- A Codex step that fails because the account's usage or spend limit is used up (for example "Your workspace is out of credits") now pauses the run, reviews included. Before, a review that failed this way counted as a round of its revise loop. `sq run --resume` redoes the round once credit is back. (#370)

## [0.25.17] - 20261221

### Added
- `ember-deepseek`, an opt-in code review recipe that runs two cheap OpenRouter models for about 4 to 8 cents a review. It did as well as the default on public pull requests but found fewer known bugs in our own code, so `haiku-line-pass` stays the default.

### Fixed
- Account ids are removed from every provider's error text, not only OpenRouter's and OpenAI's. Errors from Codex and the Claude SDK are copied into review files the same way.
- A plan pipeline that finds nothing to work on now says which plan it read and what is in it, for example `plan 180 has 9 slices: 9 deprecated`, in the run output and in `--dry-run`. Before, it printed `0 items` and looked like finished work.
- `sq onboard` on a project that has a plan but is not registered with Context Forge now asks to register it first. Before, it sent you straight to `cf next`, which had no project to read.

## [0.25.16] - 20261217

### Added
- New model aliases through OpenRouter: `muse-ember`, `minimax4`, `glm54` and `gemini4-hydrogen`.

### Changed
- `sol` and `sol-r` now use GPT-6.2 Sol, `astra` uses GPT-6.3 Astra, and `deepseek4-flash` uses the December 14 build of DeepSeek V4.1 Flash.
- Squadron now installs Codex 0.178 or later. Older versions refuse GPT-6.2 Sol and GPT-6.3 Astra on a ChatGPT plan.
- Prices of the built-in OpenRouter aliases are up to date, so reported costs are closer to what you pay. `ling-flash` is no longer free.

### Removed
- The `grok-code` and `trinity` aliases. OpenRouter no longer lists their models.

### Fixed
- A failed OpenRouter or OpenAI-compatible call no longer puts the provider's raw response, which can include your account id, into review files and error messages. They now give the status code and the provider's message; the full response goes to the log.

## [0.25.15] - 20261215

### Changed
- `P6`, `P56` and `P456` code reviews now look only at what changed. A finding outside the changed lines no longer gates: it goes to an "Outside the change" table in the review file (`sq review code` does the same for a slice or `--diff`). After the first round, the reviewer is sent only what the last revise changed, is told the earlier findings and must not raise them again, and the review lists the ones still open as carried (`carried-from:`) beside an "Earlier findings" table. A round whose revise changed no reviewable file calls no reviewer. The pipelines turn this on with `round_scope: changes`; `round_scope: whole` (the default) keeps the old behavior.
- `sq stats outcomes` counts carried findings in their own "Carried findings" table.
- The `code` review template asks the reviewer to name every place a defect occurs. Measured on the public set, mean recall was 63.7% before and 64.7% after, so it ships.

### Fixed
- The `findings-addressed` judge no longer triggers an extra "ask once more for the review" turn and a WARNING on every call; its template now sets `output: decisions`.

## [0.25.14] - 20261214

### Added
- Pipeline reviews now record what happened to each CONCERN and FAIL finding. A revise step numbers the findings and asks the writer to answer each one: `fixed`, `wrong`, `intended` or `not-worth-fixing`, with a reason. `/sq:monitor` records the outcomes of the findings it handles.
- `sq review outcome show` lists those records for a review file, and `sq review outcome set` records an outcome after a run, for example for the findings of a loop's last review.
- `sq stats outcomes` counts the outcomes per recipe, reviewer and category.

## [0.25.13] - 20261214

### Added
- `haiku-line-pass-verified`, a shipped review recipe: `haiku-line-pass` plus two verifiers, `sol-r` then `opus-high`, that check each CONCERN only one reviewer raised. A CONCERN both verifiers dispute no longer fails the review or reaches the reviser; it stays in the review file with their reasons. Select it with `--model haiku-line-pass-verified` or `--param review-model=haiku-line-pass-verified`. It needs `OPENROUTER_API_KEY`, and no pipeline uses it by default.
- Recipes take a `verifiers` list of model aliases that confirm or dispute findings after the dedupe stage. Not with `combs`; `sq benchmark recall run` refuses such a recipe, and `report --real-work` flags its rows `disputed counted as kept`.

### Fixed
- A review file whose frontmatter held `---` inside a value (a recorded search such as `grep ^# --- Slice`) was refused by the commit gate as unreadable, which paused the pipeline. The frontmatter now ends only at a `---` on a line of its own. Two older reviews that were read with part of their frontmatter cut off are now read whole.

## [0.25.12] - 20261213

### Added
- A design review loop that is not converging now pauses instead of spending more rounds: when the latest review has no fewer FAIL findings, and no fewer FAIL plus CONCERN findings, than the one before it. On by default in `P4`, `P45` and `P456` (`on_not_converging: checkpoint`).
- `pipeline.document_max_lines` config key: a pause on a longer document recommends splitting the slice. No limit unless set.

### Fixed
- Producer stats no longer report zero revise rounds, or drop their usage, for a loop you accepted with `--decision accept` after a pause.

## [0.25.11] - 20261213

### Fixed
- An unreadable metrology record is warned about once per command, not once per scan of the store. `sq benchmark report` printed the same warnings eight times over.

## [0.25.10] - 20261212

### Changed
- `/sq:monitor` rules on a parent-conflict pause itself and resumes the run when the design is the document that should change. It still waits for the Project Manager when the parent would change, or when it cannot tell which document is right.

## [0.25.9] - 20261211

### Fixed
- A review call that hangs no longer hangs the review, and the pipeline step and run with it. Each call is stopped after `review.call_timeout_s` seconds (default 3600) and the review fails with a timeout error, recorded like any other provider failure. A Codex turn timeout is now reported as a timeout error too (#354).

## [0.25.8] - 20261211

### Removed
- The agent daemon and its commands: `sq serve`, `sq spawn`, `sq task`, `sq message`, `sq history`, `sq agents list` and `sq shutdown`, with the `/sq:spawn`, `/sq:task`, `/sq:list` and `/sq:shutdown` skills. Amoeba now covers this ground. `fastapi` and `uvicorn` are no longer installed with squadron. Run `sq install-commands` to remove the old skills from your IDE (#118).

## [0.25.7] - 20261210

### Fixed
- A pipeline commit or merge no longer halts the run when the repository's hooks take over 30 seconds. They now get 10 minutes (`pipeline.git_write_timeout_s`), and `sq runs wait --json` reports why a git fault ended a run (#381).
- Head-to-head benchmark replays can no longer reach GitHub, the judged diff leaves out archived devlogs, and `sq benchmark slice-cases sample --exclude` drops slices a sandbox cannot replay (#413).

## [0.25.6] - 20261210

### Added
- A pipeline step's `allowed_tools` accepts the groups `read`, `write` and `shell` as well as tool names, and `sq tools` lists the groups and tools.
- A revise step on an OpenAI-compatible model (such as an OpenRouter alias) now gets the file under revision and its parent documents in the prompt, since that model holds no earlier conversation. Claude and Codex prompts are unchanged.

## [0.25.5] - 20261209

### Added
- `sq run <pipeline> --until STEP` runs a pipeline's top-level steps up to and including `STEP`, then stops; a resume stops at the same step.
- `sq benchmark slice-cases build` builds slice cases from git alone, across several projects at once (`--repo` once per project), with no sandbox and no model call. It prints the reason for every slice it leaves out.
- `sq benchmark slice-cases sample --from SET --set NAME --count N --seed S` draws a seeded sample of a case set, spread across its projects, as a new case set.
- `sq benchmark report` on a slice benchmark prints a head-to-head report: the writers and the shipped code ranked by pairwise score with intervals, each writer against the shipped code, the effect of review, side measures with their n, and a footer with the judge, pair states, noise share and the checks below. There is no composite score. `--json` gives the same model, and `--judge-model` picks one judge when two judged.
- `sq benchmark judge-check BENCHMARK_ID --count N --seed S` lets you read a sample of the judge's picks with its quoted reasons and mark each reason true or not and mattering or not.
- `sq runs wait --json` gives a paused agent's whole final text as `checkpoint.reply`, beside `checkpoint.question`, which holds only its last 400 characters.
- `sq benchmark prune-legacy` lists the stored benchmark records the new code cannot load and the records that depend on them; with `--yes` it deletes them.

### Changed
- A slice benchmark replay runs the project's own `P6` pipeline through its code-review revision loop, so the writer's result includes the review's revisions. The replay also keeps the diff from before the first review.
- The judge compares each pair of implementations in both orders and stores the reasons for its pick with quotes from the diffs. It compares each writer with the other writers, with the shipped code, and before review with after review. It refuses to judge when it is one of the writers, and a pair too large for its prompt is recorded as over size instead of being dropped.
- Grading records measured counts only (suite results, new tests, edits, suppressions, lint and type totals, review findings) and no longer decides pass or fail from hidden tests. The grader version is now 3, so older grades are not reused.
- A replay whose leak scan finds something is flagged, not dropped from the benchmark.

### Removed
- Fix cases, case qualification, hidden-test grading and the fairness rule, with `sq benchmark fix-cases` and `sq benchmark yield`.

### Upgrade note
- Run `sq benchmark prune-legacy` once, then `sq benchmark prune-legacy --yes` after copying the metrology store directory aside. Records from before this release (fix cases, qualifications, older grades and what depends on them) cannot be loaded and make every store scan log a warning until they are removed. Public benchmark records are kept.

## [0.25.4] - 20261208

### Changed
- The default code review (`haiku-line-pass`) merges findings that both of its reviewers raised into one, and lists those first, because they are far more likely to be real (85% matched a known bug on 50 public PRs, against 25% of findings raised once). Nothing is dropped: a merged finding carries both write-ups. `haiku-xhigh-x2` reviews use the same order and now keep the second write-up too.
- A recipe's `dedupe` also works with two different reviewers, not only with one reviewer at `repeat: 2`.

### Fixed
- A pipeline no longer mistakes an agent's old timer for its reply. An agent could set itself a wake-up that fired during a later step; the pipeline took that answer as the step's result, reviewed and committed work that had not been done, and then stopped with "could not read the model's context window". Pipeline agents can no longer set timers.

## [0.25.3] - 20261207

### Changed
- A pipeline now tells each agent it dispatches that it is running one step of a pipeline, so the agent does not start its own review, next phase or merge, and asks when it is stuck instead of ending. Steps that take files or an earlier reply as input, or that must reply in a set format, are sent their prompt unchanged.

### Fixed
- `sq benchmark public-cases import` stops with a clear error when Docker runs out of disk space, instead of rejecting every remaining candidate.

## [0.25.2] - 20261203

### Fixed
- Codex calls (the `sol`, `terra` and `luna` aliases) no longer leave a saved thread behind, so reviews stop filling the Codex and ChatGPT desktop sidebars. Set `codex.persist_threads = true` to keep them.

## [0.25.1] - 20261203

### Changed
- `/sq:monitor` waits in 50-minute chunks (`sq runs wait --timeout 3000`, re-waiting on exit 4), so a long pipeline step no longer outlives the session's prompt cache.

## [0.25.0] - 20261202

### Added
- Public benchmark cases: `sq benchmark public-cases import --set NAME --count N --seed S [--repo OWNER/NAME]` qualifies a seeded sample of SWE-bench Verified (each image pulled, entered in a container sandbox, and its gold patch resolved by the dataset's own harness) into a case set, and `public-cases show CASE_ID` prints a case. `sq benchmark run` replays a public set under two arms, producer only and producer plus the review loop; `grade` grades each replay with the set's harness at a `$0.00` bound; `report` shows one row per config and arm, with paired comparisons and cost, and no composite score. Docker and `uv` are needed.
- The `fix-reviewed` pipeline: the `fix` step with a built-in review, followed by a revise loop until the review passes.
- `sq stats defects [PATHS]...` charges the lines that later fix commits changed to the model named in the `Co-Authored-By` trailer of the commit that wrote them, and reports per writer the lines written, lines fixed, and a rate per 1,000 lines over a fixed window (`--window-days`, default 30). It reads git history only: no model call and no network.

### Changed
- A standalone `review` step reads `slice` only from its own config (a pipeline `slice` param no longer reaches it) and needs cf only then; a slice-less `code` review covers the diff since the run's first head.
- A pipeline's tasks commit now also stages the slice design when it changed, as a parent document. A tasks review's resolution often updates the design, and those edits used to be left out of the commit with a warning.

## [0.24.49] - 20261201

### Added
- The commits a pipeline makes itself (`feat: implement slice N`, round commits, a fix pipeline's `fix:`) now end with a `Co-Authored-By: <model id>` line for each model dispatched since the run's previous commit, so git records which model wrote the work. The effort the dispatch sent follows in parentheses, as in `claude-sonnet-5-5 (high)`. A loop's collapsed commit keeps the `Co-Authored-By` lines of the commits it replaces, including ones the agent wrote. Commits made by `sq run --prompt-only` are not stamped: squadron dispatches no model there.

## [0.24.48] - 20261201

### Added
- A slice's merge commit now lists the issues its design says it closes, one `Closes owner/repo#n` line each, so GitHub closes them when the merge is pushed (#411).

### Fixed
- `sq run --resume` and `--step-done` now run in the directory the run started in, not the shell's, and say so when they move; a recorded directory that no longer exists stops the resume (#398).

## [0.24.47] - 20261201

### Changed
- Summaries are no longer copied to the clipboard by default, in built-in pipelines or `/sq:summary`; they are still saved under `~/.config/squadron/runs/summaries/`. Turn copying back on with `sq config set summary.clipboard true`, or use `/sq:summary --clipboard` for one summary. A `clipboard` emit in your own pipeline still copies (#380).

### Fixed
- `sq run --resume <id> --decision accept` records the acceptance on the review file (`pmAccepted: YYYYMMDD`, verdict unchanged) and commits it. Before, the accept lived only in run state, so `cf status` and `cf next` kept reporting the slice as review-failed. Needs Context Forge 0.19.30 or later to read the key (#404).
- A pipeline step that Context Forge refuses (for one, `cf build` for task breakdown when the design review is missing or below threshold, cf 0.19.30) fails with cf's message and hint as plain text, not a raw JSON blob (#405).

## [0.24.46] - 20261130

### Fixed
- A run no longer pauses or fails on whether the agent's text ends a line with a question mark. A phase step that wrote no artifact but left some text pauses with that text as the question; an implement step pauses when task items are still unchecked (after its continuations on the SDK path, straight away on other providers), and a finished one that ends on a question no longer pauses. Answer with `sq run --resume <id> --instructions "<answer>"` (#406).
- `sq run --help` says `--resume` takes a failed run as well as a paused one.
- A review's recorded verdict is never milder than its worst finding. A reviewer that tags a finding `[FAIL]` and then writes `CONCERNS` in its summary is recorded as FAIL, with `verdictSource: derived` and the reviewer's own verdict kept as `statedVerdict` (#408).

## [0.24.45] - 20261130

### Changed
- `sq review pr` runs recipe reviews, so `--model haiku-line-pass` works on pull requests as it does on `sq review code`.

## [0.24.44] - 20261130

### Added
- `P4`, `P45` and `P456` pause their design loop when a FAIL finding in the slice review says the design contradicts a file it was written from, such as the architecture document, and ask the Project Manager for a ruling. Answer with `sq run --resume <id> --instructions "<ruling>"`.

### Changed
- An implementer's `BLOCKED:` line pauses a run only when its reason is one of the guide's five: unauthorized spending, missing credentials or access, an unauthorized deploy, release or merge to main, an action that cannot be undone, or a scope or contract change. Anything else sends the agent back to the task instead of waiting on you, and the implement prompt now says what BLOCKED is for.
- `/sq:monitor` clears a paused run itself and resumes it, unless the pause is an irreversible action, a release, merge or push to main, something outside this machine, or a scope or cross-slice contract change. It no longer trusts every `BLOCKED:` line.

## [0.24.43] - 20261130

### Changed
- Design and tasks review loops in `P4`, `P5`, `P45`, `P456` and `P56` stop revising once the review is CONCERNS or better, then apply the remaining findings once with no further review. Set `-p document-pass-threshold=review.pass` to keep revising until PASS. Code review loops are unchanged.
- Revise rounds resolve each review finding one of three ways: change the design, add a one-line entry to the design's Test Cases section for an edge case, or cut the scope. Slice reviews ask for a Test Cases line instead of more prose, and task reviews check every listed case has a test, so designs stop growing with each round.
- Slice and task reviews grade an edge case as a concern only when it happens in normal use or loses or corrupts data; other edge cases are notes and do not send the loop back to revise.
- Revise rounds act on CONCERN and FAIL findings only; a NOTE can correct a wrong fact or remove text but never adds material.

## [0.24.41] - 20261129

### Added
- Recipes can run one reviewer twice (`repeat: 2`) and have a cheap model merge the findings both runs raised (`dedupe: <alias>`). Each merged finding names the other run's title and location. The shipped `haiku-xhigh-x2` runs `haiku-xhigh` twice and merges with `haiku`.

### Changed
- In `P4`, `P5`, `P45`, `P456` and `P56`, the first review of a design or task file uses the new `first-review-model` param (default `haiku-xhigh-x2`), and `review-model` now covers only the revise-loop reviews. To use one reviewer for every review, set both.
- A recipe review runs its reviewers, and both runs of a repeated reviewer, at the same time, so `haiku-xhigh-x2` takes about as long as one `haiku-xhigh` review.

## [0.24.40] - 20261129

### Removed
- `sq review resolve` and the `NNN-resolution.*` files it wrote. Nothing read them: `cf` gates on the review's own verdict. To clear a stale FAIL after fixes, run the review again.

## [0.24.39] - 20261129

### Added
- Long implement steps no longer fail with "Prompt is too long". A dispatch's session is replaced with a fresh one, seeded with a summary, at the agent's next commit once its context passes `pipeline.context_rotate_tokens` (200000), or at the next tool call past `pipeline.context_ceiling_tokens` (500000), and the step continues there. Step metadata gets a `context` block (#394).
- `sq benchmark recall run` runs recipes whose reviewers have `reviewer_options`: a `tools: false` reviewer is called with `--no-tools`, and its `rules` file is sent. `haiku-line-pass` can now be measured on your own case sets, and `sq benchmark recall report` scores it from those outputs (#393).
- `sq benchmark run --sample N` replays only that sample index (repeatable), so a benchmark can run one sample per case first and the rest later without starting a new benchmark. `--retry-harness` together with `--case` or `--sample` now reruns only the replays those filters select and keeps the other records.

### Changed
- `sq review code` with no `--model` now reviews a diff with `haiku-line-pass`, as P6 does. `default_model_code` and `default_model` still come first. A review with no diff (`--files` alone), with `--no-tools` or with `--profile` keeps `haiku-xhigh`. Pass `--model haiku-xhigh` for the old single reviewer.

### Fixed
- Tasks reviews no longer fail a task file for each existing test it does not list by name when the file states a rule that covers that test. A test no rule covers, or one whose needed change the file forbids, is still a finding (#402).
- The `branch: merge` step no longer squashes a slice branch into one commit before merging. The branch's commits reach the target as they were made; `git log --first-parent` still shows one line per slice.
- `sq benchmark run` no longer marks a replay as leaked for a `gh` or `git` call that cannot read the case's answer: `gh auth status`, `gh repo view --json nameWithOwner`, `command -v gh`, a `git fetch` with no remote, or a clone of another repository. A `gh` command that reads from a repository, and git pointed at the case's own repository, still count (#376).

## [0.24.38] - 20261123

### Added
- The shipped recipe `haiku-line-pass` is now the default code review of `P6`, `implement`, `implement-plan`, `P56`, `P456` and `sq run review`: a `haiku-xhigh` review plus a no-tools `haiku` line pass, where only findings in the behavior categories set the verdict. The others stay in the review file under "Not gating". Set `review-model: haiku-xhigh` for the old single reviewer.
- `P56` and `P456` have a new param, `code-review-model`, for the code review alone. Their `review-model` now sets only the design and tasks reviews, so `-p review-model=X` no longer changes the code reviewer; pass `-p code-review-model=X` for that (#390). Recipes can now give a reviewer `tools: false` and a `rules` file, and set `keep_categories`.
- Model alias `neon` for Google's Gemini 4 Neon (`gemini-4-neon`, Gemini API key). It runs at Google's default effort, which is high.
- Model alias `neon-medium`: the same model at medium effort.

### Changed
- `sq run review` no longer reviews with `sonnet` by default; it uses `haiku-line-pass`, as P6 does. Pass `--param model=sonnet` to keep it.
- A recipe's comb now keeps every finding it verifies as a true behavior defect. Before, it also dropped true findings it judged unlikely or minor, some of them critical (#389).

### Removed
- The shipped recipes are now `haiku-sol-luna` and `haiku-solr-luna`. `haiku-sol-opus`, `haiku-sol-luna-opus` and `haiku-solr-luna-opus` are no longer shipped: their `opus-high` comb dropped real findings (#389). A pipeline or `sq review --model` that names one now fails before the run starts; switch to one of the two new names.

### Fixed
- A code review in a revise loop now sees that round's fix. Before, it was given the committed diff, which was one round behind, so a fixed finding was raised again. `sq review code <slice>` on a checked-out slice branch likewise includes uncommitted work (#395).

## [0.24.37] - 20261121

### Fixed
- A design or tasks step whose agent leaves the document without readable frontmatter (for example a revise round that drops the closing `---`) now fails with an error naming the file. Before, the run printed two "stamp failed" warnings, committed the damaged file and reviewed it (#385).

## [0.24.36] - 20261121

### Changed
- Reviews get the guide's rule files marked for review (`general.md`) from `project-documents/ai-project-guide/project-guides/rules`, as well as the project's own. A project rule file of the same name replaces the guide's.
- `review.inject_conventions` now defaults to false: the whole `AGENTS.md` or `CLAUDE.md` is no longer put into every review prompt. Move project rules reviewers must check into a rule file marked `steps: [review]`, or set the key true.

## [0.24.35] - 20261121

### Added
- A rule file marked `steps: [review]` with no `paths` is sent to every review, for every provider. Use it for the rules reviewers must check (design rules, core principles).
- Config key `review.inject_conventions` (default true): set it false to stop putting the whole `AGENTS.md` or `CLAUDE.md` into every review prompt once those rules live in rule files.
- Every review file records what the reviewer was given and what it opened: `injected` (each file put in the prompt, with size, hash and whether it was whole), `filesRead` and `searches` (from the model's tool calls). A provider that reports no tool-call record gets `readRecord: unreported`. Pipeline run state stores `files_read` and `searches` for dispatch and review steps (#382).
- Reviews take a recipe name wherever they take a model (`review-model`, a review step's `model`, `sq review --model`): several reviewers and comb filters run as one review with one verdict and one review file. Three recipes ship; add your own in `project-documents/user/recipes/`.
- `sq benchmark recall report --real-work`: counts and cost of the recipe reviews your project has run.
- Benchmark replays that pause for the PM are resumed with one standing answer, up to three times within the replay's cost cap, and the record counts the pauses. Replays no longer start `pipeline.on_pause_command`.
- `sq benchmark recall run/report/label --recipe` takes a recipe name such as `haiku-sol-opus`; a file path still works.
- Recipe `haiku-solr-luna-opus`: the D11 recipe with `sol-r` (OpenRouter) in place of `sol`, so it runs without Codex credits.
- Document review files record the blob of the document they reviewed and of its parent (`reviewedBlob`, `reviewedBlobCurrent`, `parentBlob`, `parentBlobCurrent`), so a review of an uncommitted edit can be traced to the text it read.
- `sq metrology ingest-reviews` also ingests slice, tasks and arch reviews, keeping their own finding categories and blob stamps.

### Fixed
- Claude reviewers no longer get the project's conventions twice. Squadron already puts `AGENTS.md` (or `CLAUDE.md`) in every review prompt; Claude Code was also loading `CLAUDE.md` and any `.claude/rules` file matching a file the reviewer opened. Reviews and judges now load no Claude Code settings, and the conventions file is listed in the review's `injected` record.
- Claude agents with a declared tool list no longer load your MCP servers and claude.ai connectors (mail, drive, calendar). A review could have called them, and their definitions added about 55k tokens to every turn.
- Benchmark leak scan: a confined Claude producer is no longer marked `leaked` for reads its sandbox denied or for running its own toolchain. Leak rules version is now 3.
- Tasks and slice reviews now check the plan against the existing code: what each task or design section would break in code and tests that already exist, whether its claims about that code are true, and whether every state a step can leave behind has a command that ends it (#382).
- Slice, tasks and arch reviews must account for every section of the document in a `## Coverage` section. A PASS that leaves a section out becomes CONCERNS and names the sections; the review file records `sectionsInDocument`, `sectionsCovered` and `sectionsNotCovered` (#382).
- Slice, tasks and arch reviews (and the judges that compare those documents) now put the whole document and its parent in the prompt for every model. Before, a model that could read files was given only the paths and decided for itself how much to read, so a review could report on part of a document. Documents under review have no size limit (#382).
- `sq benchmark run`: slice cases no longer fail before the writer starts, and Claude producers can no longer read files outside their sandbox (your home folder, other repositories). New config key `pipeline.claude_settings` passes Claude Code settings to pipeline sessions.
- Building fix or slice cases while `sq benchmark recall run` is running no longer deletes the recall run's working folders.
- Benchmark sandboxes (recall reviews, replays, fix and slice case qualification) build at commits that declare git submodules instead of failing; submodule folders are left empty. Rebuild fix and slice cases to pick up commits that failed this way.
- `sq metrology ingest-reviews` files findings under their own category instead of `other` when the review already uses the current category names.
- `sq metrology ingest-reviews` counts a file once when the paths you pass overlap.
- Standalone `sq review` uses the same reviewers as the pipelines: `haiku-xhigh` for slice, tasks and code (were opus, opus and sonnet), and `fable-medium` for arch (was opus). The P2 arch pipeline also reviews with `fable-medium`, which costs more per review than before.

## [0.24.34] - 20261118

### Added
- `sq benchmark recall` measures which code-review setup finds real escaped bugs: load case files (`cases add`), import the hand-run results (`import`), run reviewer and comb recipes with a cost bound and caps (`run`), decide undecided hits (`label`), and compare recipes with recall ranges and paired intervals (`report`).
- `sol-r` alias: sol through OpenRouter, billed per call, for when the ChatGPT plan's Codex credits run out.

## [0.24.33] - 20261117

- First published release of the 0.24.32 changes below; 0.24.32 was tagged but never reached PyPI.

## [0.24.32] - 20261117

### Added
- `sq benchmark slice-cases build --set NAME` turns a project's completed slices (recorded by `sq metrology slice-ranges`) into benchmark cases: the slice design and task file as they stood at the fork are the task and the landed branch is the reference. A slice that cannot be a case (landed twice, merged the target into its branch, no task file, no code change, no regression tests left) is counted by reason in `sq benchmark yield`, which now shows slice-case rows beside the fix-case rows.
- `sq benchmark run` replays slice cases through `sq run P6 --producer-only` in a scrubbed sandbox registered with cf inside the sandbox's own home, so your cf project list is untouched.
- `sq benchmark judge BENCHMARK_ID --max-cost USD` judges slice-case implementations pairwise from their diffs (bookkeeping files removed), each pair in both orders and each replay against the reference. It states its cost bound first, stops at the run cap, and skips pairs already judged. A case whose prompt is over `benchmark.judge_max_prompt_chars` is not judged and is counted.
- `sq benchmark report` shows slice cases in their own table (headed `no regressions`) and, once judged, a pairwise section: a strength per config, the reference as a line that is never ranked, and a verdict per pair of configs.
- Config keys `benchmark.judge_model` (the judge's alias, no default) and `benchmark.judge_max_prompt_chars` (default 400000).
- Model aliases `hy4`, `hy4-flash` (Tencent Hy4), `minimax31-flash` (MiniMax M3.1 Flash) and `terra` (GPT-6.1 Terra on your ChatGPT plan).

### Changed
- Built-in pipeline defaults now follow the review benchmark: every review step uses `haiku-xhigh`; slice designs are written by `fable-medium`, architecture and task breakdowns by `opus-high`. `P56` and `P456` gain a `tasks-model` param. Override any of them with `-p`.
- `judge-cycle`, `findings-addressed-cycle`, `compose-gate-example` and the review pools now use `minimax31-flash`, `hy4`, `mimo` and `glm-flash`, the cheap reviewers that found the most design flaws in the review benchmark.

### Removed
- Model aliases `minimax` (MiniMax M3, use `minimax31-flash`), `glm52` (use `glm-flash` or `glm53`), `sonnet-medium`, `opus-medium` and `fable-high`. The built-in effort variants are now `haiku-xhigh`, `sonnet-high`, `opus-high` and `fable-medium`; define any other in `~/.config/squadron/models.toml`. A pipeline that names a removed alias fails with an unknown-model error.

### Fixed
- `sq benchmark grade`'s review now sees a producer's edits to `*.toml`, `*.yaml` and `*.yml` files (dependencies, tool settings). Lockfiles, docs, data and images are still left out. Grades made before this are a different grader version, so the report treats them as older (#335).
- `sq run fix` with a Codex model can now change files. The fix step ran Codex read-only and ended "fix blocked: The workspace is read-only". A fix now gets the same project rules as an implementation (#330).

## [0.24.31] - 20261115

### Added
- `sq run fix <issue>` reads the issue from GitHub (every comment included) and fixes it the way the fix rule says: a test that fails for the reported reason, the change, the project's own format, lint, typecheck and test gates, and one `fix:` commit with `Fixes #<issue>`. `-p issue-file=PATH` uses frozen issue text instead. It refuses a dirty tree up front, never pushes or posts, and works from `/sq:run fix` too.
- `sq review slice <path>` and `sq review tasks <path>` now save the review when the file name follows the naming convention (`104-slice.name.md`) and Context Forge lists that file under that slice, exactly as `sq review slice 104` would. Other names still run unsaved, with the warning saying why (#142).
- `/sq:monitor [run-id]` (Codex: `$sq-monitor`) watches the pipeline running in this repository until it stops, then reads its reviews, fixes the findings that are valid and important, drops the rest with a reason each, and saves a `/sq:summary`. A paused run is reported with what it needs: the reset time, or the decisions behind a `BLOCKED:` task (#320).
- `sq runs list --json` entries now carry each run's `params` (slice, models), `started_at`, and for a running run its `active_step` and `liveness` (`live`, `stale`, `orphaned` or `unowned`) (#192).
- `-p commit-to=current` makes the fix commit on the checked-out branch instead of the integration target, so a fix can run in a repository that Context Forge does not know.

- `sq run <pipeline> <slice> --producer-only` runs only the step that writes the code (for `P6`, `implement`) and stops after its commit, with no review, close-out or merge. It refuses a pipeline with several such steps, and runs from the slice's own branch only. It also works with `--prompt-only` and from `/sq:run`.
- `sq benchmark run --set NAME --model ALIAS … --max-cost USD` replays a case set's fix cases: for each case and model it runs the producer in a clean sandbox, stores the diff and a record (outcome, cost, a scan for reads of your checkout or the code host), and prints the cost bound before it starts. A run that hits its cap exits 2 and resumes where it stopped; an interrupted run is reported and its leftover sandbox removed. `sq benchmark replay-show RECORD [--diff]` prints a record or its diff.

- `sq benchmark grade BENCHMARK_ID --max-cost USD` grades a benchmark's replays and each case's reference fix in fresh sandboxes: the hidden tests, the start commit's own suite, a lint and type snapshot, and a fixed code review of the diff. It prints its cost bound first, stops at the cap with exit 2, and resumes where it stopped. Edits to existing tests, tool config and added suppressions are counted, never honored.
- `sq benchmark report BENCHMARK_ID [--json]` prints per-config pass fractions, a paired bootstrap comparison ("not distinguishable" when the interval spans zero, "too few cases" under five), review findings flagged as from an unmeasured reviewer, cost and time, and every absence. `/sq:benchmark` mirrors both.
- `sq benchmark yield` adds a measured sample-count line when a graded benchmark has enough cases.

### Changed
- A review run with `--no-tools` now tells the model it has no tools and no longer sends the SDK's tool-use preset, so the model writes the review instead of ending its turn on tool calls it cannot make.
- A capped SDK run now stops at the cap inside a dispatch, not only after each action.

### Fixed
- A review run with `--no-tools` on the SDK no longer sends the Claude Code tool prompt and now tells the model it has no tools, so models stop answering with tool-call text and no review.
- A pipeline with no step that uses Context Forge no longer calls `cf` when it starts.
- A review or other SDK call that hits a usage limit (or a login or server error) now fails with the CLI's notice, such as "You've hit your 5-hour limit · resets 11:20am", instead of returning that notice as the model's reply with verdict UNKNOWN (#325).

## [0.24.28] - 20261112

### Fixed
- A review or summary step with `allowed_tools: []` now fails before its model call, with `tool_isolation`, when its provider would still run tools (an SDK summary's shared session, or a provider that cannot drop its own tools), as dispatch steps already do (#306).
- The findings-addressed judge's spend now counts toward the run's totals, `sq stats` and `pipeline.max_cost_usd`, and `sq review resolve` prints what its judge call cost (#294).
- A planning pipeline (design, tasks or architecture commit) started from the wrong branch now stops before its first step, naming the branch it expected, instead of spending a dispatch and review and failing at the final commit (#277).
- `sq run --resume --item` on a `tasks-plan` or `slices-plan` run no longer flags an item "dependency N not complete" because the dependency isn't implemented yet; only `implement-plan` needs that (#298).

## [0.24.27] - 20261111

### Added
- `sq benchmark fix-cases build --set NAME` turns a project's issue-closing commits into fix cases: each commit is checked and either qualified (a real bug fix with hidden tests that fail before the fix and pass after it, written against the packaged API and without patching project code) or rejected with a named reason. `sq benchmark fix-cases show COMMIT|CASE` prints the verdict for each test.
- `sq benchmark yield` reports, per project and pooled, how many commits qualified, why the rest were rejected, and whether that many cases can tell two configurations apart.
- `/sq:benchmark` runs these commands from Claude Code and Codex.
- The `branch: merge` step squashes a slice branch's commits (implement passes, review fixes, DEVLOG entry) into one `feat: implement slice N` commit before merging. A branch with only one commit, or with commits already pushed, is left as it is.

## [0.24.26] - 20261110

### Fixed
- A code review no longer keeps PASS when most of the diff never reached the model (#309), or when a large diff got fewer successful tool calls than a floor (#311). Either caps it at CONCERNS. Limits: `review.max_unseen_diff_fraction`, `review.large_diff_chars`, `review.min_tool_calls_large_diff`.
- Review artifacts show an `Evidence:` line beside the verdict with tool calls made and diff characters seen (#311).
- `sq benchmark` copies carried login files into the sandbox instead of linking them, so a tool can no longer rewrite your real login (#301).

## [0.24.25] - 20261109

### Added
- `sq benchmark` sandboxes on the `sdk` profile now carry `CLAUDE_CODE_OAUTH_TOKEN` (from `claude setup-token`) when it is set, so a macOS Keychain login no longer leaves the sandbox without credentials.

### Fixed
- `read_file` no longer rejects a call that names the same file as both `path` and `paths` (#310). A call that names different files still errors, and the error now says what the call sent.

## [0.24.24] - 20261107

### Added
- `sq benchmark auth-check` reports whether each provider profile's login still works in the scrubbed producer environment, and `sq benchmark sandbox REV` builds a history-free sandbox at a commit, installs its locked environment, and can run its tests with failures classified.
- `sq runs list --json` lists runs as JSON with each run's status, working directory and checkpoint. Run files now record the directory a run started in.
- A dispatch step with `allowed_tools: []` now runs on Claude (SDK) models instead of failing with `tool_isolation` (#299). It runs one-shot with no tools, no `CLAUDE.md` or settings and no Claude Code system prompt; any tool use fails the step. `sq run --validate --strict` reports a no-tools step whose model cannot be isolated.
- `pipeline.on_pause_command` starts a command, detached, whenever an `sq run` ends paused (#302). It gets the run id as its last argument and runs in the run's directory, after the run lock is released. `--no-pause-hook` skips it for one run.

## [0.24.23] - 20261105

### Fixed
- Effort sent is now recorded on every dispatch path: compaction, the replay judge, and the findings-addressed gate and `sq review resolve` (which now run at their alias's `effort`, so cost and latency can change). `sq _dispatch-run` takes `--effort`. `sq replay report` merges aliases that sent the same thing into one row; replays recorded before this release report as separate rows until re-run.
- SDK dispatches no longer fail with "JSON message exceeded maximum buffer size" when the agent edits a file larger than 1 MiB.
- An implement step no longer ends with task items still unchecked (#293). If the agent stops early, for example to wait on a background task-checker, the session is prompted to continue; if it still checks nothing off, the step fails with `unfinished_tasks` instead of running review and merge on partial work. A rerun of a slice branch that has commits but unchecked items now continues the implementation instead of skipping it.

## [0.24.22] - 20261104

- First published release of the 0.24.21 changes below; 0.24.21 was tagged but never reached PyPI.

## [0.24.21] - 20261104

### Added
- `sq run --max-cost <usd>` and a pipeline file's `max_cost_usd` set a dollar cap for one run or one pipeline, overriding `pipeline.max_cost_usd` (#241).
- `sq run --io-dir <dir>` reads dispatch steps' `prompt_files` from, and writes their `reply_file` and `delivered_prompt_file` to, that directory instead of the working directory (#292).
- A `commit` pipeline step commits only files matching its `paths` globs, and refuses if anything else changed, HEAD moved during the run, or the branch is not the integration target (#292).

## [0.24.20] - 20261104

### Fixed
- `-p a=1, b=2` (a space after the comma) now works on `sq run` and the `sq review` commands instead of failing with `expected key=value` (#291).
- `tasks-plan` and other per-slice loops no longer log a "cannot resolve slice" traceback from the item-reset summary step.

## [0.24.19] - 20261104

### Fixed
- A model alias's `effort` now applies to pipeline steps that run in the shared SDK session (dispatch, summary, compact). The session opens at the effort of its first step; a later step asking for a different effort runs at the session's and logs a warning. Usage records show the effort actually used (#216).

## [0.24.18] - 20261103

### Added
- Planning loops resolve the notes their final review leaves before they finish, so the document, its review and the resolution land as one commit instead of needing a hand-made follow-up commit.

## [0.24.17] - 20261103

### Added
- An implement step now checks the slice design for `pending-pm` decisions before it starts. If any are pending, the run pauses naming each one and spends no model call; answer them in the design and `sq run --resume <id>` (#240).

### Fixed
- `sq pipelines list` keeps a built-in that a user or project pipeline shadows in the Built-in group and its count, marked `shadowed by user` (or `project`); every hidden level is listed (#283).
- A review finding citing a range that ends one line past the end of the file (`path:24-356` on a 355-line file) is no longer marked `location_verified: false`; it is a sloppy span, not a phantom citation (#196).
- `sq stats producers` no longer pools `sq replay` runs with observed runs; new replay runs are marked and left out, and the footer counts them. Replay runs from before this change are not marked and still count (#229).

## [0.24.16] - 20261103

### Added
- `sq review slice|arch|tasks|code` accept `-p review-model=<model>` as an alias for `--model`, so the `sq run` form works. Any other key is an error; giving both with different values is an error (#286).

### Changed
- `review.max_file_size_bytes` now caps each file's part of a code review's diff instead of the whole diff, so a big diff of small files is no longer cut. When a file is still cut or left out, the reviewer is told which, the review artifact lists them, and a PASS that never read them is capped to CONCERNS naming them (#278).
- Code reviews are told to read the files behind a finding before reporting PASS. A review that was given tools and read nothing now says so: a **Coverage** line in the artifact, and a warning in the log when every tool call failed too (#279).

### Fixed
- `sq run` no longer needs a registered Context Forge project for a pipeline whose steps don't use it, such as one made only of plain dispatch steps, so it can run from any directory (#288).

## [0.24.14] - 20261102

### Added
- Dispatch steps can read files and earlier replies and write their own: `prompt_files`, `reply_from`, `reply_format: json`, `reply_file` and `delivered_prompt_file`. A step sees only what you give it, and a failed step never leaves a half-written file. See the Pipeline Guide (#284).
- `sq run <pipeline> --validate --strict` also fails on step keys the step type does not read, so a typo is caught instead of ignored. Plain `--validate` is unchanged (#284).

### Changed
- A dispatch step with `allowed_tools: []` on the SDK or Codex now fails before the model call (`failure_kind: tool_isolation`) instead of running with tools. Use a model whose provider runs no tools of its own, such as an OpenRouter alias (#284).

## [0.24.13] - 20261102

### Changed
- Planning loops now leave one commit per document. When a loop that commits each round finishes, its round commits, the phase commit before it, and any commits the dispatch agent made along the way become a single commit (`docs: add slice 202 design (review: PASS)`). History is rewritten only when the commits are provably the loop's own, unpublished, and still the tip of the target branch; otherwise it is left alone with a warning. The old round commits stay reachable under `refs/squadron/pre-collapse/` (#257).

### Fixed
- Pipeline summary steps now read the slice's design and task files and the run's reviews, so a summary written after `sq run --resume` carries the slice's content, not just commit subjects. A summary model that is not Claude gets `read_file` for this unless the step declares its own tools (#282).
- `/sq:summary --restore` with no key restores the session's own summary (`interactive`) even when a pipeline run saved a newer one; with no interactive summary it still takes the most recent. Restore a pipeline summary with `--key` (#282).

## [0.24.12] - 20261101

### Removed

- `sq squash` and the `squash` pipeline step. Planning pipelines no longer fail at a squash step. A pipeline file that still has a `squash:` step fails to load with a message telling you to delete it.

## [0.24.11] - 20261031

### Added

- `sq metrology baseline [PATH]`: start measuring an existing project in one command. It checks your settings, prints the scope, snapshots the clean HEAD, runs the audit series there and writes the noise floor.
- `sq metrology slice-ranges`, `sq metrology snapshot --commit REV` and `sq metrology report slice|project|history`: record where each slice landed, measure any commit without touching your checkout, and roll up what a slice changed.
- `sq squash --drop-backups`: delete every `squash-backup/*` tag in one go once you're happy with your squashes (`--dry-run` lists them).

### Fixed

- `sq squash tasks N` no longer stops at a task review response that also edits the slice design.
- `sq squash` no longer says "no unpushed commit touches the artifact" when commits do touch it alongside other files; it names the newest one and the extra files.

## [0.24.10] - 20261029

### Added

- `sq onboard register-comprehension` tells cf where the newest codebase comprehension doc is. The comprehension analysis runs it after writing or refreshing the doc, so cf's Phase 2–4 builds can point at it. Needs cf 0.19.22 or later.

## [0.24.9] - 20261028

### Fixed

- An implement step whose agent stops on a question now pauses the run (`checkpoint.kind: agent_question`) instead of counting as done and going on to review and merge. Answer with `sq run --resume <id> --instructions "<answer>"`.

### Added

- `sq runs wait --json` reports `failure.agent_text`, the agent's final text, when a step failed because it wrote no artifact, so a supervisor no longer parses it out of `failure.message`.

## [0.24.8] - 20261028

### Fixed

- `/sq:onboard` adds `project-documents/ai-project-guide/`, `.claude/` and `.context-forge/` to the `/understand` ignore file before building the graph, so the guide's markdown no longer dominates it (#275).
- `sq squash` finds the revise-loop run even when a one-commit stretch (a checkbox update, a status flip) sits nearer HEAD, instead of reporting `nothing to squash`. When there is truly nothing, it now says why and names the commit that cut the newest stretch (#276).
- A user or project pipeline that overrides a built-in and lacks one of its steps (such as `squash`) now logs a warning when it loads (#276).

## [0.24.6] - 20261027

### Added

- `sq onboard` reports where an existing codebase stands on adoption into Context Forge and names the next step. `/sq:onboard` (Codex: `$sq-onboard`) runs the steps for you; `sq onboard register`, `decline` and `prompt` make the cf calls. Cf calls made by `sq onboard` time out after `cf.cli_timeout_s` seconds (default 300).
- `sq metrology ingest-reviews` writes one record per code-review file into the metrology store, so review findings can be counted. Re-running it is safe: it replaces each file's record.
- `sq review code` now asks for a category on every finding from the same ten-value vocabulary the tech-debt audit uses, plus `correctness`. A category outside it is recorded as `other` with the model's own wording kept as `rawCategory`, and the review file is marked `categoriesNormalized: true`. Older reviews are mapped to the same vocabulary when ingested.

### Changed

- Context Forge 0.19.18 or later is now required: squadron reads each slice-plan entry's `retroactive` flag, and an older cf now fails with an error naming the requirement. Phase steps now refuse a retroactive slice-plan entry.

### Removed

- `sq probe`; `sq onboard` replaces it.

## [0.24.5] - 20261025

- `sq squash` now works after other commits land on top. It finds the artifact's run anywhere in unpushed history, including under a merged slice branch. It collapses the run and recreates everything above it with unchanged content, so arch, slice and tasks can each be squashed after the slice merges. Review responses that also edit the architecture or slice plan no longer split a run. (#271)

## [0.24.4] - 20261025

- Requires certifi 2026.10.19 or newer, so upgraded installs drop the emSign root that Mozilla, Apple and Microsoft removed in October 2026.

## [0.24.3] - 20261025

- First published release of the 0.24.2 changes below; 0.24.2 was tagged but never reached PyPI (a help-text test failed under CI's forced colour).

## [0.24.2] - 20261025

### Added

- `sq squash slice|tasks|arch|plan <index>` collapses a planning artifact's create/review/revise commits into one commit, with a backup tag and `--dry-run`. The built-in planning pipelines (P4, P5, P45, P456, P56, slices-plan, tasks-plan) now do this after each revise loop.
- `sq metr` works as shorthand for `sq metrology`.

## [0.24.1] - 20261024

### Added

- `sq metrology snapshot` also records cyclomatic complexity, duplicated lines, and covered and coverable lines for Python and TypeScript. Coverage is read from a Cobertura XML report named by the new `metrology.coverage_report` key; a missing, stale or unconfigured report is recorded as absent with the reason.

### Changed

- Artifact cost stamps now record which model ran each round (`usageByModel`), so an artifact created by one model and revised by another shows each model's rounds and cost. `sq stats slice` prints the split. Older stamps are not back-filled. (#267)
- Snapshots written by earlier versions lack the new metrics, so they are skipped (with a warning) and must be retaken with `sq metrology snapshot`.

### Fixed

- A pipeline run now pauses for an answer when the agent asks a question and then recommends an option, instead of failing the step. (#266)
- A pipeline that enters a slice branch now refuses a dirty working tree at the start of the run, before it spends anything on dispatches and reviews. The verbose `compact` line shows its model instead of `template=?`. (#256)
- A pipeline code review of a slice that changed only docs or config files (markdown, yaml, json, toml, txt) now reviews the whole diff, with a warning, instead of failing the run. (#265)
- The non-interactive checkpoint warning no longer says `SQUADRON_NO_INTERACTIVE=0` suppresses it. Any non-empty value disables the checkpoint menu, and the warning now says so.

## [0.24.0] - 20261023

### Added

- `sq review` prints a `Usage:` line (tokens and cost) after every review, including with `--no-save` and when the provider fails. (#259)
- `sq metrology snapshot` measures a clean commit and records file length, function length, lint count and type-error count per language (Python and TypeScript), each with the tool, version and rule set that produced it. A metric that can't be measured is recorded as absent with a reason, never as zero.

## [0.23.8] - 20261021

### Fixed

- An agent that finishes a phase step by asking you a question, with no artifact written, now pauses the run instead of failing it. The run prints the question and `sq run --resume <id> --instructions "<answer>"`; `sq runs wait --json` reports it as `agent_question` with the question text. (#249)

## [0.23.7] - 20261021

### Added

- `sq run --resume <id> --flagged` retries every flagged and not-run item of a batch run in one command.
- The end of every paused, failed or partly flagged run prints the command that picks it up again.

### Fixed

- Hitting your Claude usage limit mid-run now pauses the run instead of failing every remaining step or batch item; resume it with `sq run --resume <id>` after the reset. `sq runs wait --json` reports it as `usage_limit` with the reset time.
- Retrying a batch item no longer refuses to start because an interrupted item left its document half-edited on the target; the edit is committed first.
- A transient "Couldn't confirm model" error when switching models is retried, and fails the step in one line instead of a traceback.

## [0.23.6] - 20261021

### Added

- `/sq:analysis understand` and `$sq-analysis understand` run the codebase-understanding skill from either dispatcher, and tell you how to install `understand-anything` and build a graph when none exists.
- `sq probe --json` reports which analysis skills and plugins are installed and how current the project's knowledge graph is.

## [0.23.5] - 20261020

- First published release of the 0.23.4 changes below; 0.23.4 was tagged but never reached PyPI.

## [0.23.4] - 20261020

### Added

- `sq run --run-id <id>` is now a supported option for choosing a run's id, and every fresh run prints `run_id=<id>` to stderr at launch, so launcher programs can track their runs (#243).
- Code pipelines (`P6`, `implement`, `P56`, `P456`, `implement-plan`) take `-p merge=false` to stop before merging the slice branch, leaving the merge to you (#245).
- `sq run --resume <id>` takes `--decision accept|retry` and `--instructions`, so a run paused at a review loop can be accepted or steered without a terminal (#246).
- `sq runs wait --json` prints a run's outcome as JSON: why and where it paused (loop out of rounds, checkpoint, blocked task), the round, the last verdict and its review file, or why it failed, plus every review file the run wrote (#244).

### Changed

- The `haiku` model alias now points to Claude Haiku 5.5.

## [0.23.3] - 20261019

### Added

- `sq review code --commit SHA` reviews just the changes one commit introduced. A short SHA works.
- `pipeline.max_cost_usd` caps what one `sq run` may spend: the run stops with an error at the action that crosses the cap. A resumed run counts from $0. See the pipeline guide.
- A run now pauses when an `implement` step leaves a `BLOCKED:` line in the slice's task files. It prints the blocker and the resume command, and runs no review or close-out until you resume.
- Architecture, slice, task and code reviews no longer raise approval gates or "ask the PM first" steps as findings.

### Fixed

- An SDK-session dispatch no longer returns early when a background agent's completion notice arrives mid-turn; it waits for that agent's follow-up turn (#239).
- Dispatches now wait for background shells (a Bash command that outlives its timeout, or Monitor) instead of returning while they run. A shell silent past `pipeline.background_idle_timeout_s` is stopped with a WARNING (#234).
- A failed `fan_out` branch now reports its own error in the step instead of "branch failed".
- `sq config set` accepts decimal values for number keys.

## [0.23.2] - 20261017

### Fixed

- Revise rounds run by `sq review --max` now record `revision_number` and usage in the revised document, as pipeline runs do.
- `sq run --resume` of a paused review-and-revise loop (P4, P5) now works; it failed with "feedback: review but no prior review in scope".
- Stamping a document no longer quotes `dateUpdated`, and a crash mid-stamp can no longer truncate the document.

## [0.23.1] - 20261017

### Added

- Design, task and architecture docs written by a pipeline now record their production cost in frontmatter, and `sq stats slice` shows it as artifact spend.

### Fixed

- Revise rounds in the built-in pipelines now stamp `revision_number` and count toward the artifact's cost; a revise `dispatch` step declares the file it rewrites with `artifact: design|tasks`. Custom pipelines copied from P4/P5 need the same key on their revise step.
- Codex steps that write no files no longer warn about running in a read-only sandbox.

## [0.23.0] - 20261016

### Added
- `sq stats slice <index>` compares a slice's planned effort with what happened: commits, fix-ups, review rounds, task groups, and recorded spend. `sq stats slices [--since YYYYMMDD]` groups completed slices by planned effort with the median and range of each measure.
- `sq stats producers [--phase design|tasks]` shows how each producer model config has done on this machine's pipeline runs: verdicts, revise rounds, accepted and failed counts, and cost per accepted artifact.
- `sq stats runs [--slice INDEX] [--pipeline NAME]` totals usage and cost across runs.
- `sq replay run|judge|report` compares producer model configs on a past slice. `run` regenerates its design or task breakdown under each config in a sandbox with a fixed reviewer, `judge` compares the first drafts pairwise in both orders, and `report` shows quality, cost, time, and failure rate per config with a Bradley-Terry strength.
- `sq stats producers` now ends with how many runs record the prompt they used (`k of n units carry prompt identity; m guide versions`). Every pipeline dispatch now records its prompt's hash, source, and the squadron, Context Forge, and guide versions.
- `metrology.judge_timeout_s` (default 600) bounds each pairwise judge call.

### Fixed
- `sq stats run` now counts every round of a review-revise loop. Earlier rounds were left out of the totals, so loop steps looked cheaper than they were.
- SDK step and review costs no longer include earlier steps in the same session. A summary step showed $5.35 instead of about $0.61.
- `sq stats producers` now counts a design or tasks run whose first draft passed review as accepted. They were counted as not accepted whenever the revise loop was skipped.

## [0.22.0] - 20261015

### Added
- `sq stats run <run_id>` and `sq stats reviews [--slice]` report the tokens, turns, time, and cost of a pipeline run's steps or of review artifacts, with `--json`. `/sq:stats` and the `sq-stats` skill wrap it.
- Claude SDK reviews and every pipeline LLM step (dispatch, summary, compact, review) now record tokens, turns, time, effort sent, and cost, including steps that failed.
- Review artifacts gain `cacheWriteTokens`, `costUsd`, and `costBasis`, and the digest has a `Cost:` line.

### Fixed
- Dispatch and summary steps now send the alias's `max_output_tokens` (#151).

## [0.21.9] - 20261014

### Added
- One `-p` on `sq run` can set several params: `-p review-model=sonnet,max-revisions=3` (#207).
- After a plan pipeline's `each` step completes, Context Forge is set back to the first slice it worked on (#206).

### Changed
- `sq run -m` sets the run's default model only. Steps with their own model param, such as `review-model` and `summary-model`, keep it; set those params to change them (#215).
- A malformed `-p` pair (no `=` or no key) is now an error instead of an empty value.

### Fixed
- Plan pipelines no longer pick up slices marked `deprecated`, and `cf.unfinished_slices` no longer picks up `deferred` ones (#208).
- A summary after a revise loop now sees every round, not just the first and last, and lists review findings as text (#170).
- `sq review --output json` on a judge template reports the score-derived verdict, matching the saved review (#140).
- Review parser warnings name the same finding id as the saved review (#141).

## [0.21.8] - 20261014

### Added
- Provider profiles in `providers.toml` accept `sandbox` (Codex only), to pin a Codex sandbox for every call.
- Phase and revise steps on OpenAI-compatible models (OpenRouter, local, Gemini) get `read_file`, `write_file`, `list_files`, `grep` and `bash` when the step sets no `allowed_tools`, so built-in pipelines run on any producer. `bash` is not sandboxed; see the README warning.

### Changed
- A merge step that finds unchecked task items, or a slice with no task files in Context Forge, now pauses the run instead of failing it.

### Fixed
- `sq run` now runs pipelines inside a Claude Code session instead of refusing them; `--prompt-only` is no longer required there (#144).
- Codex phase and revise steps now run with a `workspace-write` sandbox, so they write files instead of reporting success after doing nothing. Codex steps that declare any tool other than `read_file`, `list_files` or `grep` in `allowed_tools`, or write steps on a profile pinned to `read-only`, stop at the start and name the fix (#211).
- OpenAI-compatible phase and revise steps whose `allowed_tools` has no write tool now refuse to start.
- Dispatch steps now fail when every tool call failed, or when a step that must write files made no tool calls. This covers OpenAI-compatible dispatches and SDK dispatches that declare `allowed_tools`, not the default SDK path (#211).
- Failed SDK tool calls are now counted; the count was always zero.
- A missing slice plan in a dispatch step now prints one error line instead of a traceback (#202).

## [0.21.7] - 20261013

### Added
- `sq review slice|tasks|code <number> --max N` revises an existing artifact until its review passes, committing each round; `--revise-model` picks the reviser.

### Fixed
- A revise loop now stops when a round's commit fails (for example, a rejected pre-commit hook), instead of starting the next round on top of the uncommitted revision.

## [0.21.6] - 20261012

### Added

- Non-SDK dispatches (OpenAI-compatible, OpenRouter, codex) now get the project's conventions file and the rule files that apply to the step, capped by `project_rules.max_chars` (#181, #182).
- Rule files can declare where they apply with a `steps` frontmatter key (`design`, `tasks`, `implement`, `review`, `dispatch`).
- Review artifacts record `conventionsSource` and `projectRules`; dispatch steps record `project_rules` in run state.

### Changed

- Reviews read `AGENTS.md` first, then `CLAUDE.md`, then `.claude/CLAUDE.md`. An `AGENTS.md`-only project now gets its conventions in reviews.

### Fixed

- `sq run --resume` resumes an orphaned run, re-running the step it died in, and refuses a run that is still running with a plain error (#195).
- Resuming into an `each` step skips items that already passed or were accepted, instead of re-running the whole batch (#195, #59).

## [0.21.5] - 20261012

### Changed

- Slice, tasks and architecture reviews now flag an overweight artifact and name what to cut, and revise rounds may resolve a finding by cutting or deferring scope (deferrals become GitHub issues). Review loops no longer only add weight.

### Fixed

- Implement pipelines no longer merge a slice with unchecked task items. A close-out step checks off the items the branch diff verifies, and the merge refuses (naming the first unchecked items) if any remain. (#189)
- A failed dispatch inside a revise loop now ends the loop instead of letting the next review accept unrevised work and merge it. An unusable SDK session is replaced with a fresh one (logged), provider errors print as one line instead of a traceback, and a failed run that already merged says so. (#200)
- Pipeline steps can no longer start background shells. The agent is told to run the command in the foreground, so a step is finished when it returns and nothing keeps writing to the checkout afterwards. (#199)
- A missing or mistyped tool argument from a model (for example `grep` with no `pattern`) is now a one-line error result the model can correct, not an unexpected-failure traceback on stderr. (#143)
- `sq run --prompt-only` now warns when it skips a `loop`, `each` or `fan_out` step, naming the step and saying its work will not happen. Previously it skipped them silently. (#145)

## [0.21.4] - 20261011

### Added
- Tasks reviews (`sq review tasks`, `/sq:review tasks`, and pipeline `review: {template: tasks}` steps) now fail a task file that schedules a merge as a checklist item or heading, before any model runs and at no cost. The review lists each offending line; merging belongs to Phase 7, after code review.

## [0.21.3] - 20261009

### Added
- `sq pipelines copy <name> [new-name] [--project] [--force]` copies a pipeline into your user (or project) pipelines directory to edit. `sq pipelines list` marks a pipeline that shadows another source.
- `sq models init [--force]` writes a commented starter `models.toml`. `sq doctor` points to it when the file is missing.
- Review artifacts record `aiProfile`, and a `-v` run logs the profile and model each review step resolved.

### Changed
- `sq pipelines list` is colored.

### Fixed
- Error messages containing text like `[codex]` are no longer partly swallowed by terminal markup.
- `sq run ./Foo.yaml` records the run as `foo` (not the path) and resumes from the same file.
- An implement step that makes no commits now fails, and an empty slice branch is reported as such.
- `sq review --json` output includes the review's `profile`.

## [0.21.2] - 20261008

### Changed
- `sq pipelines list` puts a blank line between the Built-in, Project and User groups.
- A dispatch that writes no artifact now says so ("agent wrote no tasks artifact for slice N") instead of "no artifact path registered".

### Fixed
- `tasks-plan` no longer redoes slices whose tasks are split across files. Their per-part reviews (`.part-1`, `.part-2`, …) are now found and judged by the worst part. `implement-plan` no longer reports those slices as not ready.
- Pipeline commits stage every per-part tasks review instead of leaving them out as dirty files.

## [0.21.1] - 20261007

### Added
- `sq runs list` shows running runs: which step and item each is on, how long it has run and when it last moved. A run whose process died shows `orphaned`; one whose heartbeat is overdue shows `stale` (#190).
- `sq runs wait` exits 8 when the run's process is gone, instead of waiting forever (#190).
- `sq runs prune` removes failed, orphaned and unloadable runs and their reports, with a preview first; `--status`, `--pipeline` and `--older-than` choose what goes, `--yes` deletes.
- `sq pipelines show <name>` prints the YAML a pipeline name runs, with its source and path; `--path` prints only the path.
- `sq pipelines list -v` and `sq runs list -v`.
- Config keys `pipeline.foreground_idle_timeout_s` (default 1800) and `pipeline.run_heartbeat_interval_s` (default 30).

### Changed
- `sq runs list` and `sq pipelines list` fit the terminal width and never cut piped output. `sq pipelines list` is a plain aligned list.
- `sq runs list` prints one line about unavailable pipelines instead of one warning per run.
- A resumed run reads `running` while it runs.

### Fixed
- A dispatch whose foreground turn goes silent is interrupted after `pipeline.foreground_idle_timeout_s` and its step fails as `dispatch stalled`, instead of hanging the run (#165).

## [0.21.0] - 20261007

### Added
- `sq pipelines list` lists the pipelines `sq run` can load, grouped into built-in, project and user (#185).
- `sq runs list` lists runs you can resume, newest first, with the step `--resume` restarts at, or the open item count of a finished batch run. `--all` shows every run; `--pipeline NAME` filters (#187).
- `sq runs wait <run-id> [--timeout SECONDS]` blocks until a run finishes and exits with a code per outcome (0 completed, 1 failed, 3 paused, 4 timed out, 5 not found, 6 unreadable, 7 unknown status).

### Changed
- `sq list` is now `sq agents list`, same flags. `/sq:list` and `$sq-list` run the new command.

### Removed
- `sq run --list` (and `-l`). Use `sq pipelines list`.

### Fixed
- `sq run implement-plan` no longer reimplements a slice that is already merged but still shows open in cf, and no longer flags its dependents (#188). Item resume agrees.
- Pipeline `review` steps pick their profile the way `sq review` does: the template's `profile:` and `default_review_profile` now apply (#184).
- `sq run <pipeline> --dry-run` rejects unknown model aliases and unknown review templates, as a real run does, instead of previewing a plan that cannot run (#175).
- `sq review pr` no longer fails with "head moved since resolution" when GitHub's `refs/pull/N/head` lags the PR's real head: it reviews the real head and prints one line saying so (#186).
- Code host failures in `sq review pr`, `sq pr show` and `sq pr create` print once instead of twice, and say which sources disagreed (#186).

## [0.20.1] - 20261006

### Fixed
- 0.20.0 was tagged but never published (a CI-only test failure); 0.20.1 ships its changes.

## [0.20.0] - 20261006

### Added
- `sq run implement-plan <plan>` implements every ready slice of a plan unattended, in dependency order: branch, implement, code review, revise rounds, devlog, merge. Slices it can't finish are flagged and left on their unmerged branch; their dependents are flagged too; everything else carries on.
- Item resume: `sq run --resume <run_id> --item <index> --decision retry|accept [--instructions TEXT]` reruns one flagged item of a batch run with your decision, keeping the work already on its branch. Distinct exit codes (0 resolved, 1 flagged again, 2 refused, 3 halted).
- Batch runs write `report.json` beside the Markdown report, with a `flagKind` per flagged item and a `schemaVersion`. Both reports are rewritten after every item, and items a halted batch never reached are listed as `not_run`.
- `branch: { op: enter, plan: … }` switches cf to the plan before entering, so a batch's first slice enters even when cf points at another plan.

### Changed
- `P6`, `implement`, `P56` and `P456` revise against the code review until it passes, then accept at `accept-threshold` or pause at a checkpoint. A rerun keeps the work already on the slice branch instead of reimplementing it (`existing: keep` now works on `implement`).
- `branch enter` catches an existing slice branch up to the target (merge, never rebase) before work starts (#183).
- Only one pipeline that commits or moves cf state runs per checkout at a time; a second exits 2 straight away.
- `-p override_instructions=…` and `-p accept_decision=…` are rejected; use `--instructions` and `--decision accept`.

## [0.19.0] - 20261005

### Added
- Pipelines can enter and merge a slice branch: `- branch: { op: enter }` and `- branch: { op: merge }`. The code pipelines (`P6`, `implement`, `P456`, `P56`) now do their implement work on `{index}-slice.{name}` and merge it back, and a failed merge is aborted so your target branch is never left half-merged.
- `tasks-plan` re-reviews slices that already have tasks but no passing tasks review, instead of skipping them. A step can say `existing: keep` to review what's there rather than regenerate it.
- In batch runs over slices, a slice whose dependency was flagged is flagged too and doesn't run. Dependencies come from the `dependencies:` list in the slice design.

### Changed
- Pipeline commits stage only the files the step produced and leave your other changes alone. Messages now say what changed, e.g. `docs: revise slice 105 design, round 2 (review: PASS)`; the `devlog` step commits its own entry.
- **Breaking for custom pipelines:** an `implement` step must come after a `branch: { op: enter }` step, or the pipeline won't load. The error says what to add.
- `cf.untasked_slices` is now `cf.slices_needing_tasks`.
- `-v` shows the model a step will actually use instead of `default`.

### Fixed
- A review that was cut off by its output limit and said PASS is now reported as CONCERNS, with a finding saying why.
- A mistyped model alias (including one passed with `--param`) is rejected before the run starts, with close matches, instead of writing a bogus review.

## [0.18.4] - 20261004

### Fixed
- `P456`, `P56`, `implement` and `example` failed at once with "has no model at any cascade level" unless you passed `--model`. They run with their defaults again.
- A `summary: restore: true` step generated a new summary instead of restoring the saved one.
- `sq run` exits 1 when a pipeline fails.
- `P2` runs: `sq run P2 <initiative>` writes and reviews the architecture document for a new initiative.
- `judge-cycle` and `findings-addressed-cycle` review first and then revise, instead of opening with a revise that had nothing to work from.
- A judge review's verdict now comes only from its score. It no longer gets a verdict derived from its findings.

### Changed
- Built-in revise loops default to 2 rounds (was 3). `judge-cycle` and `findings-addressed-cycle` take `-p max-revisions=N` like the others.

### Removed
- `P0` pipeline. The concept phase is not automatable.

## [0.18.3] - 20261003

### Added
- `sq skills install`, `uninstall` and `list` take `--ide codex` and `--local`, so skill packs install for Codex too. `sq doctor` shows each pack's Codex status.
- README documents skill packs and the layout a pack uses to ship Codex skills.
- `sq install-commands --ide codex` writes the Codex sandbox rules squadron's commands need (`~/.codex/rules/squadron.rules`), so a first review from Codex no longer fails with a misleading "provider connection failed". No rule files to write by hand.
- README reorganized around the main features (reviews, pipelines, handoffs, providers), with a section on connecting accounts and writing your own pipelines.

### Fixed
- The review skills pointed at `sq model list`, which does not exist; they now say `sq models list`.

## [0.18.2] - 20261003

### Added
- `astra`, `sol` and `luna` aliases: OpenAI GPT-6 models on your ChatGPT subscription (`openai-oauth`). Their pricing shows the equivalent API cost.
- `luna-r` (GPT-6 luna through OpenRouter) and `ling-flash` (free on OpenRouter) aliases.

### Removed
- `codex-agent`, `codex-spark` and `gpt54-nano` aliases. Use `sol` or `luna` for subscription runs, `gpt54-mini` for the API.

## [0.18.1] - 20261003

First published release with the 0.18.0 changes below; 0.18.0 was tagged but never reached PyPI.

## [0.18.0] - 20261003

### Added
- The Codex provider (`openai-oauth`, `--model codex-agent`) works out of the box: squadron now ships OpenAI's official Codex SDK with its bundled runtime, so `npm i -g @openai/codex` and the GitHub SDK install are no longer needed.
- `sq auth login openai-oauth` signs in with your ChatGPT account in the browser, or with `--device-code` on SSH and headless machines. `--timeout` sets how long to wait. `sq auth logout openai-oauth` signs out, and `sq auth status` shows the signed-in email and plan.
- `sq doctor` has a `codex provider` row (SDK version, login state), and `sq setup` offers Codex sign-in as an optional step.
- Codex reviews apply the alias `effort` and record token usage in the review artifact (#171).

### Changed
- `openai-oauth` no longer treats `OPENAI_API_KEY` as a login: the Codex runtime ignores it. Use `sq auth login openai-oauth`, or the `openai` profile for API-key access.

### Fixed
- Hints and errors containing square brackets print intact in `sq doctor`, `sq setup`, `sq auth` and review errors.
- A split `sq review tasks` exits 2 when any part fails, even if another part's verdict could not be read. It used to report UNKNOWN and exit 0. A pipeline `review:` step over split task files now reports FAIL in that case too (#176).
- Code blocks inside review findings are saved intact instead of blank.
- Reviewers that read files themselves are told that cf document paths resolve under `project-documents/`, so they stop missing `user/...` paths.
- A review that fails on a network error names the error type instead of printing an empty message.
- `-vv` review output shows an excluded directory once instead of one line per file in it, and tool errors show the arguments the model sent.

## [0.17.0] - 20260930

### Added
- Model aliases take an optional `effort` (`none`, `low`, `medium`, `high`, `xhigh`). Define a variant such as `glm-flash-low` in `~/.config/squadron/models.toml` and pass it to `--model` or a step's `model:`. OpenAI-compatible models get it as `reasoning_effort`; Claude models via the SDK get `effort`, and `none` turns thinking off. Codex ignores it with a warning (#154).
- Review artifacts record the effort sent, the number of model requests (`turns`), prompt / cached / completion / reasoning tokens, and wall-clock duration, in frontmatter, the Run Digest, and `--json` output. A provider failure records what the run had used before it failed (#158).
- The `read_file` review tool accepts `paths` to read several files in one call, and the tool guidance asks models to batch reads, so reviews take fewer turns (#157).

### Changed
- `Reasoning characters` in the Run Digest is now the whole run's total, not the last turn's.
- A provider profile in `providers.toml` accepts `sends_stream_usage = false` for an OpenAI-compatible backend that rejects `stream_options`. The built-in `gemini` profile ships with it off (#173).
- Built-in pipelines renamed: `slice` is now `P456`, `tasks` is now `P56`, and `P1` is now `P0` (it runs phase 0, the concept).
- `P4`, `P5`, `P456` and `P56` now revise the design or tasks until the review passes (up to `max-revisions`), and stop at a checkpoint if it never does.
- Test-only pipelines (`test-*`) and the unfinished `app` pipeline are no longer shipped.

### Fixed
- An OpenAI-compatible review whose connection drops, times out, or gets a mid-stream error from the provider (OpenRouter's "Network connection lost.") now writes a provider-failure artifact instead of ending in a traceback (#166).
- A pipeline `review:` step over a split task breakdown now reviews every task file, not just the first. Each part saves as `part-N`, same as `sq review tasks`. The step reports the worst part's verdict, so a revise loop no longer skips when a later part falls short (#153).
- `sq review tasks` no longer crashes when one part of a split breakdown gets an UNKNOWN verdict (#153).

## [0.16.0] - 20260928

### Added
- New settings `pipeline.auto_memory` (default `true`), `pipeline.user_settings` (default `false`; turn on to load your user CLAUDE.md and user settings in pipeline runs), and `pipeline.background_idle_timeout_s` (default `1800`). `sq config` now accepts `true`/`false`-style values (#156, #163).

### Changed
- Pipeline runs and all reviews now load project settings only by default: your user CLAUDE.md and user settings (including output style) no longer apply to them. Reviews always stay project-only, so a verdict doesn't depend on who runs it. Claude Code auto-memory is on for pipeline work unless `pipeline.auto_memory` is off, and always off for reviews (#156).
- A dispatch step's `system_prompt` is now added to the Claude Code system prompt instead of replacing it. On a persistent SDK session a step `system_prompt` fails with a clear error, since the session's prompt is fixed at connect (#155).
- Review artifacts and `--output json` record the system prompt mode and settings sources each review ran with (#156).

### Fixed
- Pipeline session rotation (`compact`, `emit: [rotate]`), resume, and `summary restore` no longer give the model a turn, so summary text can't trigger actions like an unrequested `git push` (#162). Resumed runs now also carry their summary into a lazily connected session.
- A dispatch that starts background agents now waits for them to report back before the step finishes. When a dispatch still leaves no artifact, the flag shows the agent's last words (#163).

## [0.15.1] - 20260928

### Changed
- The `sonnet` alias now points to `claude-sonnet-5-5`.

### Fixed
- Running several `sq review pr` at once against one repository no longer fails at random while setting up worktrees (#133). One run's cleanup could also delete another run's live worktree; that is fixed too.
- `sq review pr` shows a worktree setup failure as an error message instead of a Python traceback.

## [0.15.0] - 20260928

### Added
- `sq run slices-plan <plan>` designs and reviews every undesigned slice in a slice plan, and `sq run tasks-plan <plan>` breaks down every designed slice whose design review was acceptable. Each revises against its review up to `max-revisions` times, flags any slice it can't get to an acceptable review, and keeps going. They replace `design-batch` (#136)
- Every `each` step now writes a batch report next to the run state (`{run_id}.{step}.report.md`) listing passed, accepted and flagged items, flagged first with the reason. `sq run` prints the counts and the flagged items at the end (#136)
- New pipeline options: `on_item_failure: continue` on `each`, `accept_if` and `skip_if_met` on `loop`, `feedback: review` on `dispatch`, `plan:` on phase steps, and the `cf.undesigned_slices` / `cf.untasked_slices` sources. See `docs/PIPELINES.md`
- Review artifacts record the pipeline run that wrote them (`runId`) and the squadron version (`squadronVersion`), and a provider-failure artifact is marked `providerFailure: true`. `--output json` includes `run_id`, `squadron_version`, `finding_scan`, and `location_verified` per finding (#139)
- A code review's saved artifact now says whether the diff was truncated before it reached the model (`diffTruncated`, plus a `**Diff:** truncated: X of Y characters` line and matching JSON fields). A truncated diff that got a clean PASS with no tool use is now flagged CONCERNS instead, with a finding explaining what was never read (#135)
- `aiModel` in a saved review now names the model that actually answered, not just the one that was requested. If a different model answered — a fallback, a remapped route — `requestedModel` appears alongside it with a warning, instead of the artifact silently naming a model that never ran (#134)
- A review whose verdict came only after squadron asked a second time is marked `recoveryTurn: true` in its frontmatter (#92)
- A model alias can set `max_output_tokens` in `models.toml`, sent as the per-request output budget. Built-in OpenRouter aliases ship with their published maximums. The Run Digest has a new `Output budget` line, and `--output json` adds `max_output_tokens` and `output_budget_exhausted`

### Changed
- Importing squadron as a library no longer loads `.env` from the current directory or resolves home-directory paths at import time. Running `sq` still loads `.env` from the current directory (#47)
- Alias `glmflash` is now `glm-flash`, and `flash3` / `flash3-lite` are replaced by `gemini-flash` (Gemini 3.8 Flash). Update any pipelines or configs that name the old aliases
- New aliases: `mimo-flash` (Xiaomi MiMo v2.6 Flash) and `muse` (Meta Muse Spark 1.3)

### Removed
- The `qwen36-free` alias. Its model is gone from OpenRouter, and the `cheap` pool no longer includes it

### Fixed
- A review whose model reasoned and then replied with nothing now gets one follow-up turn instead of failing outright
- A review that ran out of output budget no longer asks the model again for a reply that would run out the same way. The digest says the budget ran out
- A pipeline `review` step now honors `tool_use = false` on its model alias, as `sq review` already did
- A `loop:` step inside `each` now runs. It used to complete immediately with no rounds run (#136)
- `cf.unfinished_slices("{plan}")` now reads the plan it's given; it used to ignore the argument and read the active plan. The argument must be an architecture index such as `"900"` (#136)
- Phase steps set cf's slice before its phase, as cf requires; it was phase first (#136)
- `sq review … --output json` stdout is now pure JSON: "Saved review to …" goes to stderr (#139)
- `slices-plan` and `tasks-plan` on an SDK model (sonnet, opus) now start each slice in a fresh session. Every slice used to run in one session that held all the earlier slices' work. The reset is a visible `summary` step (`item-reset` template, `emit: [rotate]`) at the top of the loop body (#148)
- A `summary` step whose only output is `rotate` is skipped when there's no SDK session to reset, instead of failing the run. It used to break any pipeline that used it with a non-SDK model (#148)
- `sq run --dry-run` now expands `each` steps: the source, the items it would select (with any flag reason), and the body, including loops inside it. It used to print only the step's name, so `slices-plan` previewed as one line (#149)
- A pipeline's name is now its file name everywhere. `sq run --list`, commit messages, DEVLOG entries, batch reports and summary files used the `name:` field inside the file, so `P4` was listed as `slice-design` and saved its summaries under that key. `name:` is now optional and ignored. Pipelines whose `name:` differed from their file name save summaries under a new key from now on. `sq run P4` also now finds `P4.yaml` on case-sensitive filesystems (#147)
- The test suite no longer passes or fails based on the developer's machine: user config, git config, timezone, terminal width, credentials and `PATH` are pinned per test, and a new CI job runs the suite under a deliberately hostile environment (#47)

### Removed
- The `design-batch` pipeline. Use `slices-plan` (#136)

## [0.14.0] - 20260926

### Changed
- The `fable` and `opus` model aliases now point to `claude-fable-5-1` and `claude-opus-5-5`
- `sq review pr` saves reviews under shorter names: `pr-83-review.code.md` in a project's own reviews directory or the built-in default. With `--reviews-dir` or `review.external_reviews_dir`, where reviews from several repositories can end up in one place, the name gains the repository: `pr-83-review.code.ecorkran-squadron.md`. Existing reviews keep their old names and still work (#124)

## [0.13.3] - 20260925

### Fixed
- Shipped model pools (`review`, `high`, `cheap`) are now checked against squadron's own bundled model list, not whatever is also on your machine — a broken pool now fails the same way for everyone instead of only on a clean install (#130)
- `sq uninstall-commands` no longer follows a corrupted or hand-edited install receipt outside the install directory; an entry pointing elsewhere is skipped and reported instead of deleted (#129)
- Codex/agent-skill installs on Windows now record uninstall receipts with forward slashes, matching Claude Code installs, so they stay readable

## [0.13.2] - 20260924

### Fixed
- `sq metrology audit run` works again; it failed before doing any work because its tool list wasn't in the form the Claude provider expects (#107)
- A review whose model stops before writing its findings now gets one follow-up asking for the review, instead of saving an UNKNOWN verdict with no findings. Reviews recovered this way say so in their header (#92)
- Codex skills for long commands (`$sq-review`, `$sq-run`, `$sq-task`, `$sq-pr`) now tell Codex to wait for the command instead of checking on it every few seconds, which could use up a whole session's allowance. Rerun `sq install-commands --ide codex` to pick this up (#126)

## [0.13.1] - 20260924

### Added
- Squadron's commands now install for Codex: `sq install-commands --ide codex` writes them to `~/.agents/skills` as agent skills you invoke with `$sq-review`, `$sq-run`, and so on. `--local` installs into the current project instead, `sq setup --ide codex` runs setup with the Codex target, and `sq doctor` reports a `codex skills` row on machines that have Codex

### Fixed
- `sq uninstall-commands` removes the files an install actually wrote: a project-local install uninstalled from a different directory used to report success while leaving every file in place
- Saved reviews no longer say `slice 0` in their heading: slice reviews name their slice again, and architecture reviews say `initiative N` instead of claiming a slice
- `sq review pr` and `sq pr show` no longer fail with "base moved since resolution" for a while after another pull request merges into the base branch (#131)
- Committing tarball-installed guides no longer fails the review-verdict pre-commit gate on files outside `project-documents/user/` whose frontmatter isn't strict YAML (#132)

### Changed
- The README and quickstart explain that `cf init` now installs the guides as plain, committed files (Context Forge 0.16+) rather than a git submodule, and how to switch an existing submodule install over

## [0.13.0] - 20260921

### Changed
- Dropped the unused `anthropic` and `google-adk` dependencies from the base install; `rich` is now declared directly rather than arriving transitively (#65)

### Fixed
- Release commits (`CHANGELOG.md` + `pyproject.toml` + `uv.lock`) no longer fail the frontmatter pre-commit gate with a "different checkout" worktree message (#117)
- A missing/nonexistent working directory is now reported as such, instead of "executable not found" (#112)
- `sq setup` no longer shows a routine "not installed yet" step as a red error (#57)
- Review output at `-v` no longer floods with per-file "excluded path" lines for a policy exclusion; use `-vv` to see them (#100)

## [0.12.5] - 20260919

### Fixed
- A typo'd `--model` alias now fails immediately with the list of known aliases instead of dispatching and producing an UNKNOWN verdict that overwrites your previous review. Applies to reviews and the resolve judge. If you pass a real model ID rather than an alias, add `--profile` (#67)
- `/sq:summary --restore` with no key no longer restores a summary belonging to a sibling worktree whose name extends yours (e.g. `squadron` picking up `squadron-pr`'s). Sibling summaries are still listed and still restorable with `--key` (#103)

## [0.12.4] - 20260915

### Fixed
- SDK-backed reviews (any Claude Agent SDK model — haiku, sonnet, etc.) now report `tools_given`, `tool_calls_made`, `failed_tool_calls`, `stop_reason`, and `reasoning_chars` in the run digest. Previously these always read as not-offered/not-computed on the SDK path regardless of whether tools were actually given to or used by the model (#110)

## [0.12.3] - 20260915

### Added
- `sq pr create` opens a pull request with a title and description assembled from your branch's own artifacts: its commits, its slice design and task checklist when the branch names one, and the most recent squadron review covering its commits. Five sections, each backed by an exact fact or an explicit statement that none was available — never a guess. `--dry-run` previews the title and body before anything is written; `--base`, `--model`, `--profile`, and `--title` override the defaults
- `sq review pr` reviews a pull request without disturbing your checkout: resolve it by number, URL, `owner/repo#number`, `repo#number`, a branch, or nothing at all for the current branch, and the review runs over the PR's merge-base range in a scratch worktree. Your working tree and branches are never touched, the PR's title, body, linked issues, and unresolved discussions come along as context, and the project's own conventions are read from your checkout rather than from the PR under review. Takes the same flags as `sq review code`
- `sq review pr` results are now saved under a PR-keyed filename, alongside your other reviews when run from a planned project, or under a per-repo location in `~/.config/squadron/reviews/` otherwise. Override the location for one run with `--reviews-dir`
- `sq review pr --post` writes the review back to the pull request as one comment, attributed to you and updated in place on a repeat run rather than stacking a duplicate. See exactly what would be posted first with `--dry-run`; a comment posted against a PR whose head has since moved says so, naming both commits
- Review artifacts now carry a `verdictSource: stated | derived` frontmatter key naming whether the verdict was the model's own stated `## Summary`, or recovered from finding severities after a failed summary parse. A recovered verdict was previously indistinguishable from a stated one to anything reading frontmatter — including the pipeline gates that clear a slice on `PASS` (#97)
- `sq pr show` reports a pull request without leaving your checkout: resolve it by number, URL, `owner/repo#number`, `repo#number`, a branch, or nothing at all for the current branch, and see its record, both fetched endpoints, the merge base, the range, and the changed paths. Read-only — it never checks anything out, so it works in a dirty working tree. Add `--json` for machine-readable output
- `sq doctor` now reports whether the GitHub CLI is installed and whether its hosts file is readable, with install and login hints when either is missing. Neither is required, so a squadron install without pull-request workflows still reports healthy
- Every review artifact now carries a run digest recording what the parse saw: response length, tool calls, whether the summary and findings sections were found, and how many finding-shaped matches were seen versus kept. Previously only a degraded review kept any evidence, so a confident PASS was the least auditable artifact on disk (#93)
- The run digest now records why the model stopped, how much it spent reasoning, how many tool calls failed, and whether its response arrived with no line breaks. A review that returns a substantial answer but yields no findings used to leave nothing on disk explaining it; the artifact alone now distinguishes output that was never emitted from output that was emitted but unparseable, with no re-run and no `-vv` (#92)
- `sq review --output json` now carries `stop_reason`, `reasoning_chars`, and `failed_tool_calls` (null when the provider reports none), so a runner can tell a failed review from a healthy one and retry rather than escalating (#92)
- Committing a review artifact whose `verdict:` is missing or is not one of the review verdicts is now rejected. An unrecognized verdict used to reach a pipeline gate as `UNKNOWN` and trip a checkpoint indistinguishably from a real one. Disable with `squadron.review-verdict-gate` in `events.yaml` (#77)
- `sq review pr`, `sq pr show`, and `sq pr create` are now reachable from inside a Claude Code session as `/sq:review pr` and `/sq:pr show|create`, alongside the existing CLI commands

### Fixed
- A review whose response arrives with no line breaks at all now parses correctly instead of collapsing every finding into one and losing the verdict. Previously, a naive fix to this could report a wrong verdict (e.g. `CONCERNS` instead of the model's actual `PASS`) rather than the honest "could not parse" outcome (#96)
- **Behavior change:** committing markdown from a git worktree other than your project's default checkout is now rejected by `squadron.frontmatter-gate` if `cf` cannot confirm your staged files' frontmatter there — previously it silently reported `ok` without checking anything. If you hit this, commit markdown from the default checkout, or register the worktree with `cf` (#98)
- A review that was offered tools and made none now reports `0` in its digest and frontmatter instead of reading as though nothing was measured (#92)
- Review artifacts no longer report the template's own example as findings. A model that restated the required format before using it produced findings titled "Finding title" citing `src/module.py`, and the finding count tracked how much the model echoed the format rather than what it found (#91)
- A review whose model returns nothing now leaves an artifact naming the provider failure and why the model stopped, instead of no artifact at all. The previous run's verdict is archived rather than left in the live slot, where a pipeline gate would read it as this run's result (#84)
- `sq review code --diff <ref>` now reviews only your branch's own changes. A bare ref was compared against your working tree, so anything the base gained since you branched was reported as part of your change set (#89)
- A review whose change set is entirely excluded — a docs-only branch, say — now fails with a message naming the exclusions, instead of passing a review of nothing and clearing pipeline review gates (#62)
- `sq review` no longer reports success for a review it never saved. A run with no slice number warns and tells you how to get an artifact; a save that actually fails now exits non-zero (#70)
- `sq review slice`, `arch`, and `tasks` can now open your project's files when `cwd` points at a subdirectory — the reviewing agent is anchored at the repository root (#86)
- SDK-backed reviews are limited to the tools their template declares, so a read-only review can no longer run shell commands (#69)
- An unresolvable `--diff` ref now fails immediately, naming the ref, instead of spending a model call to find out (#89)

### Changed
- **`allowed_tools` now limits which tools an SDK agent has at all, not just which are pre-approved.** This affects every SDK agent — spawn and pipeline dispatch as well as reviews. A config that previously listed a few tools in `allowed_tools` and relied on the rest staying available (permission-gated) will now find the rest absent. List every tool an agent needs. Tool names must be squadron's canonical ones (`read_file`, `list_files`, `grep`, `write_file`, `bash`); an unrecognized name fails loudly rather than being ignored
- Minimum supported `claude-agent-sdk` version raised to 0.2.152

### Fixed
- A pipeline step could retry a rejected rate-limit response forever with no timeout, hanging indefinitely, if the rejection was the first message received. It now correctly exhausts its retry budget and fails (#30)

## [0.12.2] - 20260909

### Changed
- Bundled ai-project-guide updated to v0.17.3

### Fixed
- `sq review code --diff` and every other git, `cf`, and npm call decode output as UTF-8 on Windows locales instead of crashing on non-ASCII characters in a diff (#63)

## [0.12.1] - 20260909

### Added
- Diff-scoped code reviews now tell the reviewer the diff is partial evidence and to open the file before claiming something is missing (contributed, #83)

### Fixed
- Review templates, pipeline definitions, compaction templates, and event manifests load as UTF-8 on Windows locales (#83, follow-up)
- Pipeline state and metrology writes no longer fail on Windows after the first write (contributed, #66)
- `sq run --prompt-only` prints a one-line error instead of a traceback when a step's model or pool does not resolve (contributed, #64)

## [0.12.0] - 20260908

### Added
- A model can now be marked as unable to use tools. Set `tool_use = false` on an alias in
  `models.toml` and that model is never offered tool schemas, on any path — reviews, pipeline
  dispatch, summaries, and metrology audits alike. Aliases without the field are unaffected,
  so nothing changes for existing setups. Useful for models whose tool calling is unreliable
  enough that offering tools makes their output worse.
- `sq review` accepts `--no-tools` to run a single review without tools, even when the
  template declares them — a one-off A/B without editing any config.
- A review that ran without tools now records *why* in the saved review file
  (`toolsSuppressedReason` in the frontmatter, and in the JSON output). A suppressed run used
  to be indistinguishable from one whose template simply declared no tools.
- Internal groundwork for letting non-Claude models read files, write files, and run commands
  during a run: a tool registry and the first three tools (`read_file`, `write_file`, `bash`),
  each confined to the working directory. Nothing uses them yet — no change to how any command
  behaves today.
- Non-Claude (OpenAI-compatible) agents can now actually use those tools when given them: the
  agent calls the model, executes any tool calls it requests against the working directory, and
  keeps going until the model finishes — instead of stopping after one API round-trip. Nothing
  configures tools yet (no pipeline step or review template declares them), so this has no
  effect on any run today; it's the mechanism the next slice wires up.
- Pipeline steps can now declare which tools a model may use, via `allowed_tools` on a
  `dispatch`, `design`, `tasks`, or `implement` step — e.g.
  `allowed_tools: [read_file, write_file]`. Non-Claude models given tools this way write real
  files during a run instead of only describing what they would write. The shipped `test-p4`
  pipeline uses this on its design step.
- Pipelines can now give a non-Claude model five context-forge tools: `cf_workflow_status`,
  `cf_set_phase`, `cf_set_slice`, `cf_build_context`, and `cf_prompt_get`. Declared in
  `allowed_tools` like any other tool, they let a capable model read the project's workflow
  state, advance the phase or slice, rebuild its own context prompt, and fetch a prompt
  template — so it can drive the workflow itself rather than only editing files. The tools
  always act on the project in the step's working directory; a model cannot point them at
  another project. Configure the server launch command with `sq config set cf.mcp_command`
  and the per-call timeout with `cf.mcp_timeout_s`.
- A misspelled tool name in a pipeline is now caught when the pipeline is validated, before any
  model is called. The error names the bad tool and lists the ones that are registered.
  Previously an unrecognized name meant the step ran silently without tools, and the model
  produced prose describing a file it never created.
- Reviews run by non-Claude models can now read the code they are reviewing. Shipped review
  templates give the model `read_file`, `list_files`, and `grep`, so it can open files, list a
  directory, and search the tree on demand instead of judging only the excerpt pasted into its
  prompt. Claude-backed reviews are unchanged. Previously these models were handed tool names
  they did not recognize and reviewed with no file access at all, without saying so.
- Two new tools are available to any model given them: `list_files` (list a directory,
  optionally filtered by a glob and optionally recursive) and `grep` (search files for a regular
  expression, returning `path:line:text`). Both stay inside the working directory, and `grep`
  abandons a pattern that takes too long rather than hanging the run.
- Tool use is now visible without digging through run files. `sq run -v` prints
  `tools=N/M calls` on each step that was offered tools — so a step that was given three tools
  and used none reads differently from one that was never given any — and the same counts are
  saved into run state and review results.
- Pipeline `review` and `summary` steps now accept `allowed_tools`, like `dispatch` already
  did. A misspelled name is caught when the pipeline is validated, before any model is called.
- Reviews that can read files no longer have whole file bodies pasted into their prompt: the
  diff still anchors the review and the model fetches what it needs. Reviews without tools are
  unaffected.
- `/understand concept` generates a Phase 0 concept document for an existing codebase that has never
  had planning artifacts. It reads the knowledge graph for structure, your README for intent, and the
  filesystem for development practice (test tree, CI, lint config) before asking you anything — then
  asks just two questions about the engagement plus one confirm-or-correct on the derived
  description. Both questions are skippable, and a skipped answer is recorded as an explicit gap
  rather than guessed at. An existing concept document is never overwritten.
- `sq review -v` now prints a `Tools:` line saying which tools the run offered and how many
  calls the model made. Tools offered and never used is highlighted, because the review's
  verdict then rests on the prompt alone — previously indistinguishable from a normal run.
- Non-Claude models given tools are now told how to use them: a short block appended to the
  system prompt saying a diff cannot prove something is absent, to open the file before
  claiming a symbol is missing or say so explicitly, and to read only what a claim depends on.

### Fixed
- `grep` and `list_files` could follow a symlink out of the working directory they are confined
  to. A link inside the directory pointing outside it read as an ordinary file, so its contents
  could be searched and its path listed. Both now re-check every entry they find and skip
  anything that resolves outside, logging a warning.
- `grep` no longer reports "no match" for a file it only partly read. Files above the read cap
  were searched to that point and a match past it was silently invisible; the result now names
  each file that was only partly searched.
- `grep` rejects an over-long pattern instead of handing it to the regex engine.
- A single oversized tool result can no longer exhaust a run's conversation budget on its own —
  it is truncated, with a visible marker, before it enters the model's history.
- `agent.max_history_chars` now defaults to 1,000,000 (was 400,000). A tool result can be up
  to 64,000 characters, so the old budget was exhausted after a handful of searches and
  long tool-using reviews were cut short.
- `list_files` stops walking at a fixed number of entries instead of traversing an entire
  directory tree before trimming the output. A listing cut short says so.
- A degraded review no longer reads as a clean one. When the model's response could not be
  parsed, the saved review now says so and carries the model's actual response — at any
  verbosity, not only under `-vv`. Two messages that told you to re-run with `-vv` to see it
  were wrong and have been corrected.
- Pipeline steps declaring `allowed_tools` now work with Claude models on the one-shot path,
  instead of failing with a tool-vocabulary error. (A step routed to a persistent Claude
  session still can't change tools mid-run, and now says that's the reason.)
- Claude reviews get the CLI's own system prompt again, with the review template added to it
  rather than replacing it. Reviews were losing the tool-use discipline the CLI normally
  supplies.
- A pipeline step with no system prompt of its own no longer sends an empty one: Claude steps
  fall back to the CLI's default, and other models send none at all.

## [0.11.0] - 20260819

### Added
- New models available by alias: `kimi3`, `minimax`, `glm52`, and `glm53`, with pricing recorded so
  cost reporting works for them.
- New `/understand` analysis skill that turns an existing understand-anything knowledge graph into a
  codebase comprehension document, with a provenance block recording where every claim came from and
  how stale the graph was. Requires `jq`, and requires running the understand-anything plugin's own
  `/understand` first — this skill reads the graph, it does not analyze the codebase itself.
- Generated documents flag anything the graph could not supply with a `[GAP: ...]` marker instead of
  filling it with plausible-sounding prose.
- `.understand-anything/.trash-*/` is now git-ignored automatically, so the plugin's timestamped
  trash directories stay out of commits.
- Comprehension documents now cover seven sections instead of four, adding what the project is
  (name, description, languages, frameworks), its entry points, and its coverage limits — the last
  tells you what the analysis never looked at, so you can judge how much it leaves out.
- Every section now states the graph fields it was written from, in the section itself, so any claim
  can be traced without opening the skill.

### Changed
- README rewritten around what you actually do with squadron — workflows first, with the install
  steps reordered to match. Adds an architecture template.
- Package description now says what squadron does ("Repeatable AI workflows from the terminal") in
  place of the previous "Multi-agent squadron framework".

### Fixed
- Layer file counts were wrong for layers holding YAML or TOML files. Packaged Declarative Content
  reported 1 file instead of 34, and Project Configuration 2 instead of 6.
- Analysis silently skipped 37 real files — every review template, every pipeline definition, and
  `pyproject.toml` — because it only recognized one kind of file node. Counts now reconcile with the
  graph's own analyzed-file total.
- Dependency counts no longer drop unresolvable edges quietly; an edge that cannot be traced to a
  layer is reported by name and counted in a gap marker.
- Corrected a misleading note claiming `fingerprints.json` rewrites on every graph refresh. Reading a
  graph never writes it; only a deliberate re-analysis or the plugin's auto-update hook does.

## [0.10.2] - 20260815

### Fixed
- **Resuming a run no longer silently abandons a loop paused mid-round.** If a checkpoint inside a `loop:` body pauses the run, `sq run --resume` now re-enters that loop at the paused round instead of skipping past it — and a paused loop now logs a warning naming what round it stopped at and how many rounds it didn't run.
- **Resuming a run no longer skips past a step that failed.** `sq run --resume` returned to the step *after* a `FAILED` one, so the failure was stepped over rather than retried. Resume now returns to any paused or failed step. Note that a resumed step is recorded again on completion, so a run's `completed_steps` may now list the same step twice — once paused or failed, once completed.

## [0.10.1] - 20260811

### Added
- **A project can now bind its own Python callable to a commit, or to every pipeline action, without forking squadron.** `sq events fire commit` / `sq events list` and a project-level `events.yaml` manifest let you register a checked-in module against the `commit` or `post-action` event; squadron imports it, runs it, and fails closed with an attributed message if it breaks. See `docs/EVENTS.md`.
- **Commits with invalid frontmatter are refused automatically.** `sq setup` installs a tracked pre-commit hook that runs `cf validate frontmatter` (Context Forge ≥0.12.0) against staged markdown — bad `docType`, `status`, or dates block the commit. `sq doctor` reports whether the hook is installed and whether `cf` is available.

### Changed
- **`sq run --step-done` can now exit non-zero.** It runs the same post-action checks the in-process executor does before marking a step complete, so a prompt-only phase whose dispatch wrote no artifact no longer silently advances. A failing check prints an attributed message to stderr and the step is not recorded; `disable:` in `events.yaml` is the escape hatch.
- **The pre-commit hook now requires `uv`/squadron on PATH, not only `cf`.** It calls `sq events fire commit` instead of `cf validate frontmatter` directly, so the frontmatter gate is one of potentially several bound `commit` checks. A repo that wants the old `cf`-only gate can `disable: [squadron.frontmatter-gate]` in `events.yaml` and hand-edit `.githooks/pre-commit`.

### Removed
- **`sq validate docs` is gone.** Context Forge owns the frontmatter schema; validate with `cf validate frontmatter` instead. The `validate.docs_root` config key is removed with it.

### Fixed
- **A review finding whose location contains a colon (e.g. `"Slice design: Implementation Details"`) no longer corrupts the review's frontmatter.** The value is now quoted like its neighboring `summary` field.

## [0.10.0] - 20260803

### Added
- **`sq review resolve <n>` records whether a review's findings were actually addressed.** Point it at a slice whose review raised CONCERN-or-worse findings and it measures what changed since the review was written, settles what it can without a model call, consults a judge only for the rest, and writes a `{n}-resolution.{type}.{slice}-r{n}.md` file beside the review. It never edits the review — the resolution is evidence about the review, not an amendment to it. Exits 0 on `ADDRESSED`, 1 on `UNADDRESSED` or `UNKNOWN`, so it composes in a shell. `--no-judge` runs the free checks only; `--since REF` measures from a ref you pick instead of the review's own anchor. Also available as `/sq:review resolve`.
- **Review files now record the commit they assessed.** New reviews carry `reviewedSha:` in their frontmatter, which is what `sq review resolve` diffs against. Reviews written before this (or on a machine where git could not answer) carry no key and fall back to the review file's own commit history, with a warning saying the base is approximate.

### Fixed
- **Re-running a review no longer destroys the previous one.** `sq review code 305` still overwrites `305-review.code.<slice>.md`, but the existing content is first copied to `project-documents/user/reviews/archive/`, read back, and compared byte-for-byte; only then is the overwrite allowed. If the archive cannot be written or does not verify, the review is not saved and the command says so, leaving the original untouched. Hand-written notes in a review file previously vanished with no trace.

### Changed
- **A review that runs but cannot be saved now exits 1 instead of 0.** You still see the review — it is displayed before the save is attempted — but the file is what Context Forge and every other tool reads, so a run that leaves nothing on disk no longer reports success. A `FAIL` verdict still exits 2. If you have CI gating on `sq review` exit codes, a previously-silent save failure will now fail the job, which is the point.

## [0.9.0] - 20260802

### Added
- **A loop can now require that the prior round's findings were actually addressed, not just that a fresh review passed.** Set `policy: findings-addressed` on a `gate:` step inside the loop body and the round exits only when both hold. Cheap checks run first (a round that changed nothing, or a finding the reviewer re-found at the same place, is settled without a model call); a judge is consulted only for what's left, and only from round 2 on. Every decision writes a gate-evidence file next to the round's review. Try it with the bundled `findings-addressed-cycle` pipeline.

- **A `loop:` step can now commit every iteration.** Set `commit_each_iteration: true` and squadron commits after each round, with a message naming the iteration (`chore: loop-{name} (iteration N)`) — useful for dispatch-then-review loops that previously left zero commit history. A phase-shaped loop, which already commits automatically, rejects the option at validation time rather than committing twice.
- **Artifacts and review files a loop iteration produces now carry a `revision_number:`.** The design/tasks file a round writes, and the review file squadron authors for it, are stamped with a monotonic revision count so you can tell which round you're looking at. Absent means never stamped by squadron — it is not round 1.
- **`/sq:summary --restore <key>` can now restore a specific saved summary.** Previously `--restore` always took the most recent one, so an older summary became unreachable as soon as a newer one was written. The key is the one already shown in the picker when several exist; matching is case-insensitive, and an unknown key lists the available ones instead of quietly restoring something you didn't ask for. Bare `--restore` is unchanged.

### Fixed
- **`sq review code <N>` reviewed the wrong code on a repo using an integration branch.** The diff was always computed against `main`, so on a repo with `git.integration_branch` set — or any repo where earlier band work had already been promoted — the reviewer received the whole accumulated band instead of the slice's own changes, fanned out over dozens of already-reviewed files, and returned a confident PASS on code nothing had actually reviewed. The diff base now resolves from `git.integration_branch`, falling back to `main` when the key is unset or Context Forge isn't installed.
- **A `gate:` step inside a `loop:` body never worked.** It could not see the steps it named, so it reported `UNKNOWN` on every round regardless of what the reviews said. Gates in loop bodies now resolve their named steps normally.
- **`policy: findings-addressed` passed every round it should have failed.** Review findings arrive with lowercased severities, so the gate saw no CONCERN-or-worse findings to hold a round accountable for and fell through to whatever the fresh review said — the one thing the policy exists to prevent. It now reads the severities the reviewer actually emits.
- **A round whose review failed could be judged against itself.** If a review step produced no verdict, the previous round's review was still standing under that name and the gate read it as the current round's evidence. A loop iteration now sees only its own round's steps, and a round with no prior evidence reports `UNKNOWN` instead of passing by annotation.
- **A gate-evidence file could be unparseable.** Finding locations and notes are model-authored text, and a colon, `#`, `-` or newline in one corrupted the file's frontmatter. Frontmatter is now properly serialized.
- **A gate placed before the step it names is rejected.** Previously only `findings-addressed` gates were ordering-checked; a `most-severe` gate in the wrong position validated fine and was then silently bypassed at runtime.

- **`loop:` steps now actually converge.** A dispatch-then-review loop was re-sending the exact same prompt on every retry instead of feeding back what the prior review found — so a loop could run its full `max` iterations without ever seeing what needed fixing. Retries now include the previous iteration's findings.
- **A loop body with two reviews could silently report success while one of them failed.** `sq run --validate`/`--dry-run` now rejects a `loop:` body containing more than one review or gate when `until:` is set, with a message naming the conflicting steps and suggesting the fix (split into sequential loops).
- **A loop iteration that changed nothing left no trace.** Committing inside a loop now logs a warning when the working tree is clean after an iteration — previously this was silent, indistinguishable from a real improvement.

### Changed
- **`sq run --dry-run` now shows what's inside a `loop:` step** — its `max`, `until`, `on_exhaust`, `commit_each_iteration` when set, and each step in its body — instead of a single opaque `loop-N (loop)` line.

## [0.8.2] - 20260729

### Changed
- **`sq models list` now groups aliases by profile** instead of sorting them flat A–Z, so related models sit together — all the Claude entries in one block, the Gemini variants adjacent, and `codex`/`codex-agent`/`codex-spark` no longer split apart by their differing profiles. Order is `sdk`, `openai`, `openai-oauth`, `gemini`, `openrouter`, then anything else. Pass `--sort alias` for the previous flat ordering.

## [0.8.1] - 20260728

### Fixed
- **The install instructions pointed at a package that doesn't exist.** `sq doctor`, `sq setup`, and `scripts/install.sh` all told you to run `npm i -g @manta-digital/context-forge`, which 404s. The correct package is **`@context-forge/cli`**. If you hit this, that's why.
- **`sq doctor` hid the fix.** A warning-level row printed the problem but suppressed its `fix:` line unless you passed `--verbose` — and a missing Context Forge was exactly such a row, so the one check most likely to fail was the one whose remedy you couldn't see.
- **Every "learn more" link in `sq setup` was broken.** All seven pointed at `docs/QUICKSTART.md` headings that never existed. They now resolve, and a test keeps them honest.

### Changed
- **`sq setup` now installs things instead of just describing them.** Press Enter and it runs the install: Squadron's `/sq:` slash commands, Context Forge itself via npm, and Context Forge's `/cf:` slash commands. Failures are specific — a missing `npm` says so by name, and npm's own error is passed through rather than swallowed. `--non-interactive` still only prints the commands, so scripts are unaffected.
- **Context Forge is now reported as required, not optional.** Squadron builds every dispatch prompt through `cf`, so an install without it is broken rather than merely reduced. `sq doctor` marks it missing (not a warning) and exits accordingly.
- **`scripts/install.sh` also installs the `/cf:` commands** — installing the `cf` binary alone left you without them.
- Install docs in README and QUICKSTART now say plainly that `pipx`/`uv` install Squadron *only*, that `sq setup` finishes the job, and that `cf init` is the per-project step that follows.

## [0.8.0] - 20260728

### Added
- **`sq metrology preempt generate` and `sq metrology audit delta`** — turn a measured audit baseline into guidance, and check whether anything actually changed. `preempt generate` writes a short **pre-emption fragment** naming the issue classes your project's audit keeps finding; a pipeline opts into prepending it to a dispatch prompt with `pre_emption_fragment: <path>` on a `dispatch`, `design`, `tasks`, or `implement` step. Pipelines that don't set it are completely unaffected. `--check` reports whether the written fragment still matches the current baseline (exit 1 when stale or absent, so CI can gate on it) — regeneration is always something you ask for, never automatic. `audit delta` runs one fresh audit and compares it to the baseline **relative to the measured noise floor**: a change smaller than the floor's observed spread is reported as indistinguishable from noise rather than as an improvement, and a category with no measured floor is reported as **"no floor — delta not interpretable"** instead of being treated as significant. Every delta report carries a fixed observational disclaimer: it never claims a cause.
- **`metrology.preemption_fragment_dir`** — where `preempt generate` writes fragment files (default `~/.config/squadron/metrology/preemption`).
- **`sq metrology audit run|variance` and `sq metrology report baseline`** — measure how much a tech-debt audit's findings vary when nothing about the code has changed. `audit run` audits a project once and persists the findings; `audit variance` runs the same audit N times at one pinned commit and reduces them to a **noise floor** — the range and spread you should expect from the instrument itself. `report baseline` shows per-project, per-category counts with that floor attached, and says **"no floor measured"** rather than borrowing another project's number. Audits taken under a different prompt or model are never pooled: they are reported as separate instruments.
- **`metrology.audit_model`** — pin the model used for audits. Left unset, the CLI picks its own (measured as a 1M-context Opus — the most expensive option available, chosen silently and liable to change when the CLI updates). Pinning matters for cost and for comparability: different models return systematically different finding counts, so an unpinned model means a floor measured today may not be comparable to one measured later. All metrology config keys are now documented in `docs/COMMANDS.md`.
- **`sq metrology recommend|graduate|offers`** — turns your captured calibration evidence into an advisory recommendation for a judge's pass/concerns thresholds. `recommend` shows, per artifact level and judge configuration, whether the evidence supports graduating the judge toward auto-gate, tightening it, holding, or needs more evidence — always stating the sample count and the floor applied, never a blank. Nothing is ever mutated automatically: threshold changes are yours to make by hand. Once you've edited a threshold based on a `GRADUATE` recommendation, `sq metrology graduate` records that decision (refusing if the evidence doesn't actually support it), and `sq metrology offers` keeps listing spot-check targets afterward so a graduated judge doesn't stop accumulating evidence.
- **`sq metrology report agreement|dispersion|trend`** — the headline analysis over your captured calibration samples. `agreement` shows how often the judge's verdict matched your blind human verdict, broken out per artifact level and judge configuration (never a single blended number), each figure carrying its sample size and a low-evidence flag. `dispersion` shows how much distinct judge configurations disagree when grading the same artifact. `trend` buckets both over time (`--bucket day|week|month`). All three are read-only and support `--json` for scripting.
- **`sq metrology sample` / `sq metrology list`** — capture a blind human calibration verdict against a persisted judge result and inspect the stored samples. `sample <target>` shows the reviewed artifact and its ground truth (never the judge's score/verdict/findings) before you commit a verdict, then records it against that specific result. Samples live in a user-level store (`~/.config/squadron/metrology/`) that aggregates across every project you run — `list` returns samples from all of them. Skipping is free and never blocks; a per-project budget caps how many samples are recorded.
- **`judge-cycle`** — a new built-in reference pipeline for the judge-gated review→fix→re-review cycle: a bounded `loop` that fixes an artifact, re-judges it, auto-advances once the judge's score clears its threshold, and escalates to a human (`PAUSED`, with the last score and findings visible) if it never does. See the new "Judge-Gated Cycles" section in `docs/PIPELINES.md` for the convention, including the advisory-only (always-escalate) mode for weak-ground-truth judges.
- **`gate` step** — compose a judge verdict and a standard review verdict into a single checkpoint gate. Reduces both by most-severe-wins (a broken or `UNKNOWN` leg always dominates a passing one — never a silent pass) and gates on the combined result, with both raw verdicts preserved for auditing. See the new "Composing a judge and a review at one gate" section in `docs/PIPELINES.md`, and the `compose-gate-example` built-in pipeline for the reference shape.
- **New model aliases** — Claude Fable 5, Opus 5, Sonnet 5, Kimi K2.7, GLM 5.2, MiniMax M3, and Trinity Large Thinking, plus refreshed pricing across the existing OpenRouter and Gemini entries. Run `sq models list` to see what's available. Note that `opus` and `sonnet` now point at Opus 5 and Sonnet 5; the previous generation is still reachable as `opus4` and `sonnet4`.
- **Long-running audits now report liveness.** `sq metrology audit run|variance` prints progress while a run is in flight, so a 5-20 minute audit no longer looks like a hang.

### Fixed
- **Rate limits are now absorbed rather than hammered through.** A throttled provider triggers exponential backoff (capped by `metrology.audit_rate_limit_cap_s`, retried up to `metrology.audit_rate_limit_retries` times) instead of retrying immediately, and a campaign that hits a hard limit stops cleanly with completed runs persisted rather than burning through every remaining project on identical failures. Runs also report what throttling they absorbed, so a run that finished after ten pauses is distinguishable from one that finished clean. Usage-status notices are no longer misread as throttling, and the retry budget resets once work starts flowing again.
- SDK-based agents no longer crash on message types the installed SDK version cannot parse — unknown messages are skipped with a warning instead of aborting the run.
- `sq _summary-instructions` (used by `/sq:summary`) no longer leaves `{keep_section}`/`{summarize_section}` as literal unresolved text in rendered output.
- `sq review code <slice>` no longer silently guesses a diff range from a commit-message text search when no local branch or merge commit can be found for the slice — a wrong guess could pull an unrelated, already-merged prior slice's code into the review. It now fails with a clear error and asks you to pass `--diff` explicitly.
- `sq metrology sample|recommend|graduate|offers` now correctly resolve judge templates. Previously every judge result looked "unversioned" to these commands (templates were never loaded), which silently made a judge's calibration ineligible for graduation no matter how much matching evidence you'd captured.
- `sq metrology graduate` no longer risks graduating stale evidence when a judge template has been edited since some of its samples were captured — it now always acts on the template as currently configured, refusing with a clear message if no evidence exists yet for the current version.
- Reviews now fail immediately with a clear error when the `input` or `against` document doesn't exist on disk (stale path, typo, or an artifact a prior step never wrote), instead of silently proceeding without that document and letting the model produce a fabricated verdict. Applies to `sq review slice|tasks|arch` and pipeline review steps; a warning is also logged if a missing document is ever skipped at the prompt-injection layer. Closes [#18](https://github.com/ecorkran/squadron/issues/18).
- A pipeline `review` step with no model set anywhere now falls back to the review template's own default model instead of failing outright — matching how `sq review` already behaves.
- A judge review's saved file now shows its real PASS/CONCERNS/FAIL verdict (derived from the score) instead of always showing `UNKNOWN` — judge templates intentionally don't state a verdict in their own output, so the file previously looked unresolved even when the score clearly passed or failed.
- Review file-injection size limits (per-file and total) are now configurable via `review.max_file_size_bytes` and `review.max_total_injection_bytes` (`sq config set ...`), instead of fixed at 100KB/500KB regardless of the model's actual context window. Closes [#19](https://github.com/ecorkran/squadron/issues/19).
- A review whose model response doesn't follow the required `### [SEVERITY] Title` finding format no longer fabricates findings out of the model's own prose narration. Previously, a verdict of CONCERNS/FAIL with no parseable findings would grab arbitrary sentence fragments and present them as structured findings with invented severities — plausible-looking but meaningless. The findings list is now left empty and a warning is logged instead; the model's raw response remains visible in the saved review file either way. Closes [#20](https://github.com/ecorkran/squadron/issues/20).
- SDK-based reviews and one-shot summaries no longer mix tool-call narration ("Using tool: Bash", command output) into their saved text with no separator between messages. Previously, a review or summary that read files or ran commands mid-turn could end up with its actual prose mashed together with tool-use markers into one unreadable, unparseable run-on line — which could also corrupt the very `### [SEVERITY]` structure a review's findings are parsed from. Tool-call messages are now excluded entirely, and remaining content is joined with newlines. Closes [#22](https://github.com/ecorkran/squadron/issues/22).
- The `judge-cycle` pipeline's fix step now actually sees what the prior judge review flagged, instead of repeating the same generic instruction every iteration — it was converging by luck (or not at all) rather than by acting on feedback.
- A pipeline `review` step relying solely on a review template's own default model (no CLI/action/step/pipeline/config override) no longer fails with a false "no model at any cascade level" error before the pipeline even starts.
- A malformed judge threshold override (e.g. a non-numeric `pass_floor`) no longer discards an already-completed review with no file written at all — it now degrades to an `UNKNOWN` verdict (logged as a warning) and the review is still saved.
- A judge review persisted as JSON (`as_json=True`) now shows its real threshold-derived verdict instead of always showing `UNKNOWN`, matching the markdown output for the same run.
- `sq review code` no longer sends its template-specific rules (`.claude/rules/review-code.md`) to the model twice in the system prompt — it was inflating prompt size on every run with a configured rules directory. Closes [#24](https://github.com/ecorkran/squadron/issues/24).
- Pipeline dispatch steps (design/tasks/implement, via `SDKExecutionSession`) no longer mix tool-call narration ("Using tool: Bash", command output) into the response text passed to later pipeline steps, with no separator between messages — the same class of corruption fixed for reviews and summaries in #22. Closes [#23](https://github.com/ecorkran/squadron/issues/23).

## [0.7.0] - 20260714

### Added
- **`docs/QUICKSTART.md`** — new guide covering how to verify your install (`sq doctor`, `sq setup --check-only`), the full six-profile provider matrix, and where to go for your first review or pipeline run. Linked from the README.
- Review templates can now be marked as **judges** via a `judge:` block (with optional `pass_floor`/`concerns_floor`). For judge templates, the verdict is always derived from the numeric score by threshold — never the model's own stated verdict — and every result now carries a `provenance` field (`"judge"` or `"review"`) so consumers can tell how a verdict was produced. A score that's missing or out of range yields `UNKNOWN` (never a silent pass), each logged as a warning. Thresholds can be overridden per pipeline step via a `judge:` key.
- **`judge.tasks-vs-slice`** and **`judge.slice-vs-arch`** — the first two judge templates, scoring a task breakdown against its parent slice design and a slice design against its parent architecture, respectively. Each produces a numeric score with a per-criterion rationale and findings instead of a verdict. Usable via a pipeline `review` step (`template: judge.tasks-vs-slice`) or directly through the review API; not yet exposed as an `sq review` CLI subcommand.

### Fixed
- A pipeline's `design`/`tasks` phase step no longer reports success when the dispatched agent ends its turn without writing the expected design or task file. The step now fails immediately at the dispatch point (not one step later at review, with a misleading error), so an unattended run stops observably instead of silently limping forward.
- `sq review code` run without a slice number, `--diff`, or `--files` (or with a non-numeric slice argument) now errors out instead of silently running an unscoped review — which could produce a confident, fully-fabricated result citing files that don't exist in your project.
- Saved review files now record the actual project name in their `project:` frontmatter field, instead of always writing `squadron` regardless of which project the review ran in.

## [0.6.2] - 20260628

### Added
- **`sq skills uninstall <pack>`** — remove a pack's installed files using an install receipt written at install time. Removes only the files `install` wrote; unrelated files you added to the pack directory are left untouched. Reports a clear error (no traceback) if the pack is not installed.
- **`sq doctor` Skill Packs section** — `sq doctor` now lists every pack in the manifest with installed / not-installed status, and shows `fix: sq skills install <pack>` for any pack not yet installed. Included in `sq doctor --json` output.
- **`sq skills install <pack>`** — install a skill pack from a `skills.toml` manifest. Supports local paths, bundled packs, and GitHub sources (`github:<org>/<repo>`). Copies `.md` files to `~/.claude/commands/<prefix>/` or the dispatch file location. Idempotent.
- **`sq skills list`** — show all packs in the active manifest with their source, surface type, and install status (Installed / Not installed). The `analysis` pack is now visible out of the box (no `skills.toml` required).
- **`skills.toml` manifest format** — declare skill packs at `~/.config/squadron/skills.toml` (user-level) and/or `<project>/.squadron/skills.toml` (project-level). Project-level entries win on name collision.
- **`analysis` skill pack** — bundled with squadron. Run `sq skills install analysis` to install the `tech-debt-audit` skill to `~/.claude/commands/analysis/`. Works offline with no GitHub token.
- **`/sq:analysis` dispatcher** — routes `/sq:analysis tech-debt-audit` to the installed tech-debt-audit skill. Install via `sq install-commands`.
- **Shipped default manifest** — squadron now ships a built-in `skills.toml` that pre-declares the `analysis` pack, so `sq skills list` shows available packs even before the user creates their own manifest.
- Review results can now carry an optional numeric **score** (0–100) and a per-criterion **criteria** breakdown alongside the existing PASS/CONCERNS/FAIL verdict. When a review response includes a top-level `score:` line, the score is parsed and surfaced as a first-class field: written to the review file's frontmatter as a top-level `score:` (greppable without reading the body), included in JSON output, and recorded on the run state. Score-less reviews are unchanged. (Foundation for upcoming LLM-as-judge scoring; no review template emits a score yet.)

## [0.6.1] - 20260604

### Added
- `sq setup`: new command that walks a fresh user through the full Squadron install sequence in one invocation. Interactive by default (pauses at each step); use `--non-interactive` / `-y` to emit all steps without prompting, or `--check-only` for a fast one-line summary. Supports `--profile <name>` to scope provider steps to a single profile.
- `scripts/install.sh`: bootstrap script for new users with no Squadron installed. Detects `uv`/`pipx` and `npm`, installs `squadron-ai` and `@manta-digital/context-forge`, then hands off to `sq setup`. Fetch with `curl -sSL https://raw.githubusercontent.com/ecorkran/squadron/main/scripts/install.sh | sh`.
- `sq doctor`: new command that inspects the runtime environment and reports configured providers, integrations, and config files. Exits 1 when a required item is missing. Use `--json` for machine-readable output and `-v` to show optional items.

### Fixed
- `sq setup` / `sq doctor`: the Claude Code check now reports whether the Claude Code CLI is installed (the dependency the `sdk` provider authenticates through) instead of whether you happen to be running inside a Claude Code session. Installing from a normal terminal no longer shows a misleading warning or pauses on a re-detect prompt; the step is informational and never blocks.

## [0.6.0] - 20260512

### Added
- **Container step classification**: `sq run --explain` now reports classification for `each`, `loop`, and `fan_out` steps by descending into their inner steps. Container steps appear as a dim header row with inner-step rows indented with `↳`. `fan_out` pipelines (pool-ref or literal alias list) produce correct `sdk_required` / `non_sdk` / `pool_uncertain` results in `--explain` output and for session-construction decisions.
- **`sq run --explain <pipeline>`**: Print a per-step classification table and pipeline shape summary without executing. Shows each step's resolved alias, model ID, profile, classification (`sdk_required` / `non_sdk` / `pool_uncertain`), and rationale. Accepts `--model`, `--param`, and `--strict` to show what classification a real run would use with those overrides.
- **Lazy pool-auth default**: `sq run` no longer connects a Claude session at startup for pool-uncertain pipelines. The session is connected on-demand the first time a step actually resolves to an SDK model. Claude auth is skipped entirely for runs where pool selection never picks a Claude model.
- **`--strict` flag** (`sq run --strict`): Opt in to the pre-245 eager-connect behaviour for pool-uncertain pipelines. Also configurable per-pipeline via `auth_policy: strict` in the pipeline YAML.
- **`auth_policy` YAML field**: Pipelines can set `auth_policy: lazy` (explicit default) or `auth_policy: strict` in their YAML header. CLI `--strict` overrides the YAML setting.
- Pipeline classification gates SDK session construction — non-Claude pipelines no longer require Claude auth. `sq run my-non-claude-pipeline` completes without spawning a Claude CLI process.
- Pipeline classification pre-scan: Squadron now classifies each model-dispatching step (`dispatch`, `review`, `summary`, `compact`) as SDK-required, non-SDK, or pool-uncertain before the pipeline runs.
- Non-SDK models (e.g. `minimax`, `gemini-flash`) now work correctly in prompt-only/IDE mode (`/sq:run`). The dispatch renderer emits a `sq _dispatch-run` command for non-SDK profiles; the IDE harness runs it via Bash instead of silently using the calling session.
- New hidden subcommand `sq _dispatch-run` for pipeline-internal use: accepts `--prompt-file`, `--model`, `--profile`, `--param` flags and invokes a one-shot non-SDK dispatch.

### Fixed
- `sq run … --param model=<non-sdk>` (pure-CLI mode) now correctly dispatches to the non-SDK provider instead of silently routing the prompt through the persistent Claude session. Mixed pipelines (some steps Claude, some non-SDK) route per-step correctly; `metadata.profile` in run state now accurately reflects which path executed.
- SDK synthetic errors (`ResultMessage.is_error=True`) are now caught and surfaced as `ProviderAPIError` before any response text is returned, preventing silent writes of error text into design artifacts.

## [0.5.1] - 20260427

### Added
- Multi-step loop bodies: `loop:` can now wrap a `steps:` sequence (e.g. `dispatch:` then `review:`) and re-run the whole block per iteration, with the same `until` / `on_exhaust` / `max` semantics as the single-step form.
- Loop iteration count is now reported on completed step state in run JSON (you can see how many times the loop actually ran).
- Every review finding (PASS included) now carries a `location:` field, so review output is consistent and findings can be deduplicated cleanly across multiple reviewers.

### Changed
- Pipeline reviews are silent by default. Pass `-v` or `-vv` to `sq run` (or `/sq:run`) to opt in to verbose review output; previously `-v` was hard-coded.
- `review.yaml` no longer takes a `template` param — the pipeline is purpose-built for code reviews. **Breaking** for callers that passed `--param template=...`.

### Fixed
- Top-level `loop:` steps now actually run instead of failing validation with `Unknown step type loop`.
- `loop`, `each`, and `fan_out` step types now load correctly in prompt-only mode (previously raised `KeyError`).
- Checkpoint pause now shows the review's findings instead of "No structured findings". Closes [#12](https://github.com/ecorkran/squadron/issues/12).
- Pipeline code reviews no longer silently produce `UNKNOWN` with no findings; the diff is now assembled and injected automatically when the review step has a `slice:` set.
- Checkpoints now stop on `UNKNOWN` verdicts (treated like `FAIL` / `CONCERNS`); a missing review still passes through unchanged.
- Review findings missing or with placeholder locations (`-`, `global`, `n/a`, `none`, empty) are normalized to the explicit `unverified` token, and a WARNING is logged. Resolves [#10](https://github.com/ecorkran/squadron/issues/10).
- Review parser warns on suspect finding locations: a WARNING fires when a cited path isn't in the diff (code reviews) or doesn't exist on disk (any template). Both are observational; findings are never modified.

## [0.5.0] - 20260424

### Added
- `compact:` step now works in all execution environments. In `sq run` (true CLI), the existing session-rotate flow is preserved. In IDE/Claude Code CLI (prompt-only), `/compact` is dispatched automatically via `claude_agent_sdk.query()` and the pipeline awaits `compact_boundary` before continuing.
- `summary: restore: true` mode: re-inject a previously captured summary into the current session. Use after `compact:` to preserve a summary artifact across context reduction.
- `CompactAction` registered in the action registry as `ActionType.COMPACT`.

### Changed
- `compact:` step no longer implicitly captures a summary artifact. Pipelines that relied on `compact:` producing a summary must add an explicit `summary: emit: [file]` step before `compact:`. See PIPELINES.md for the recommended compose pattern.
- `compact:` YAML fields: `template`, `keep`, and `summarize` are no longer meaningful (silently ignored). Use `model` and `instructions` instead.

## [0.4.2] - 20260417

### Added
- `fan_out` step type: run the same inner step concurrently against N models and reduce results via a configurable `fan_in` reducer (`collect` or `first_pass`).
- Pool-based fan-out: set `models: pool:<name>` with `n: N` to draw N models from a named pool and run them in parallel.
- `FanInReducer` protocol for registering custom reducers at import time (used by slice 189 for ensemble review).

### Fixed
- `fan_out` steps now execute correctly in SDK pipeline runs (the session guard was over-broad; branches always run without a session).
- OpenRouter and other non-SDK models in `fan_out` now route to the correct provider; previously the resolved profile was dropped on a second alias lookup, causing all branches to fall back to the Claude SDK provider.
- Concurrent `fan_out` branches with the same inner step name no longer collide in the agent registry; each branch gets a unique agent name suffixed with its branch index.
- `sdk_query` (one-shot agent dispatch) now retries on `rate_limit_event` instead of failing; mirrors the existing retry logic in client/session mode.

## [0.4.1] - 20260415

### Added
- `sq review code <N>` now resolves the correct diff for slices merged directly to main (no surviving branch) by grepping commit messages for the slice number.
- `sq review code --fan N` flag accepted as a placeholder for future fan-out support (slice 182); currently warns and proceeds normally.

### Fixed
- `sq review code` was running `git diff` from the config `cwd` (e.g. `project-documents/user`) instead of the git root, causing empty diffs and UNKNOWN verdicts.
- Language-specific rules files (e.g. `python.md`) were not injected because quoted paths in block-list YAML frontmatter (`"**/*.py"`) were not stripped of quotes during parsing.
- `CLAUDE.md` is now injected into review prompts for API-only providers (e.g. OpenRouter) that cannot read files directly; headings are demoted to match the rules hierarchy.

## [0.4.0] - 20260414

### Added
- **Pool-based model selection.** `pool:` is now a first-class model specifier at every
  cascade level (`--model pool:<name>`, pipeline YAML, action config). Squadron transparently
  rotates through pool members per the pool's strategy; every selection is recorded in the
  run state file.
- **`sq pools` CLI command group.** Inspect and manage model pools:
  - `sq pools list` — Rich table of all configured pools (Name, Strategy, Members, Source)
  - `sq pools list <name>` — detail view: pool metadata, members table, last 10 selections
  - `sq pools reset <name>` — clear round-robin position for a named pool
- **Built-in model pools.** Three pools ship out of the box in the alias registry:
  `review` (round-robin, mid-tier), `high` (random, strongest), `cheap` (cheapest).
  User overrides in `~/.config/squadron/pools.toml` layer on top.
- **Four selection strategies:** `random`, `round-robin`, `cheapest`, `weighted-random`.
  Round-robin position persists across runs in `~/.config/squadron/pool-state.toml`.

## [0.3.14] - 20260412

### Fixed
- Non-SDK summary models (e.g. minimax via openrouter) no longer produce empty
  or hallucinated summaries. Prior pipeline step results (dispatch responses,
  review findings, build_context output) are now assembled into a context block
  and prepended to the instructions sent to one-shot summary models. SDK-session
  summary paths are unaffected.

### Added
- `dispatch` is now a valid pipeline step type in YAML. Accepts optional `prompt`
  and `model` fields. Enables direct dispatch steps without wrapping in a phase
  step (design/tasks/implement).

## [0.3.13] - 20260411

### Fixed
- `/sq:summary --restore` no longer reports wrong filename when restoring in a
  project with a single summary file. The CLI now always emits the selected
  filename on stderr, and the slash command parses it explicitly instead of
  relying on a nearby example value.

### Added
- "Hallucination traps in prompts" rule added to CLAUDE.md — prevents placing
  hardcoded example values near fill-in slots in model instructions.

## [0.3.12] - 20260411

### Fixed
- `compact:` pipeline steps now work correctly in prompt-only mode. Previously,
  every pipeline using `compact:` (P6, slice, tasks, app, example) would stall
  because the prompt-only renderer emitted a literal `/compact [...]` string
  that Claude Code never interpreted as a slash command. `compact:` now routes
  through the same `summary` action as SDK mode, producing a proper summary
  action with `emit: [rotate]`.

### Changed
- `compact:` in pipeline YAML is now a pure step-type alias. The runtime
  `CompactAction`, `ActionType.COMPACT`, and `_render_compact` have been removed.
  All summary/compaction logic is now unified under `SummaryAction`. Existing
  pipeline YAML files using `compact:` require no changes.

## [0.3.11] - 20260411

### Added
- `/sq:summary` now writes the summary to disk (`{project}-interactive.md`) so
  `/sq:summary --restore` can restore it in a new session, exactly like pipeline
  summaries.

## [0.3.10] - 20260411

### Added
- Checkpoints now show an interactive menu instead of always exiting. When a
  review checkpoint fires during an SDK pipeline run, you can choose:
  - **[a] Accept** — use the review findings as instructions for the next step and
    keep going without restarting.
  - **[o] Override** — type custom instructions and continue in-place.
  - **[e] Exit** — save state and exit (previous behavior, unchanged).
- The resume command (`sq run --resume <run-id>`) is shown in the menu so you
  always know how to pick up where you left off after an Exit.
- Non-interactive environments (piped stdin, `SQUADRON_NO_INTERACTIVE=1`) default
  to Exit silently so CI pipelines never hang.
- Prompt-only checkpoint instructions now describe all three choices so a human
  operator knows exactly what to do at each checkpoint.

## [0.3.9] - 20260411

### Added
- Summary and compact pipeline steps now accept any configured model alias,
  not just Claude models. You can use openrouter, gemini, or local models
  as your summary model by setting `model:` on the step.
- Using `emit: [rotate]` with a non-SDK summary model now fails immediately
  with a clear error instead of silently misbehaving.

## [0.3.8] - 20260411

### Added
- Phase pipelines (P1, P2, P4, P5, P6) now write summaries to disk automatically.
  After any phase pipeline run, `/sq:summary --restore` will find the summary
  without needing a run-id.

### Fixed
- CI pyright failure introduced in 0.3.5; `main` is green again.

## [0.3.5] - 20260410

### Added
- `emit: [file]` in a pipeline summary step now writes to a standard path
  (`~/.config/squadron/runs/summaries/{project}-{pipeline}.md`) when no
  explicit path is given. The file is overwritten each run (latest-only).
- `/sq:summary --restore` — seeds the current conversation with the most
  recent pipeline summary for this project. No run-id needed; works after
  both SDK and prompt-only runs.

## [0.3.4] - 20260409

### Added
- `/sq:summary [template]` slash command — generates a structured summary of
  the current conversation and copies it to the clipboard. Intended for the
  `/sq:summary` → `/clear` → paste workflow. Uses your configured
  `compact.template` by default.

### Removed
- PreCompact hook subcommand removed; it was dead code since 0.3.3.

## [0.3.3] - 20260408

### Added
- `summary` pipeline step type — captures a session summary and sends it to
  one or more destinations: `stdout`, `file`, `clipboard`, or `rotate`
  (compact the session in place). `compact:` remains a supported alias.
  Add `checkpoint: true` to pause after the summary emits.
- `minimal-sdk` compaction template ships with Squadron for clean
  third-person summaries suitable for seeding a fresh session.

### Changed
- `sq install-commands` no longer installs a PreCompact hook — the hook API
  doesn't reliably override compaction instructions in practice.

### Fixed
- API errors returned as assistant text (e.g. `API Error: 500 …`) are now
  treated as dispatch failures. Previously the pipeline continued to the next
  step as if dispatch had succeeded.

## [0.3.2] - 20260407

### Fixed
- `sq run` was broken for all SDK pipelines — the Claude Agent SDK stopped
  accepting runtime permission-mode changes. Permissions are now set at
  session start.
- PreCompact hook payload was malformed, producing a "Hook JSON output
  validation failed" error in Claude Code sessions.
- `.squadron.toml` is now gitignored so per-developer config isn't
  accidentally committed.

## [0.3.1] - 20260407

### Added
- `/compact` in Claude Code now uses your Squadron compaction template
  automatically. Configure with `compact.template` (template name) or
  `compact.instructions` (literal text override) in your Squadron config.
  Install via `sq install-commands`.
- `sq run --status` now shows whether a run used SDK or prompt-only mode.
- Pipeline names are now case-insensitive on all platforms.

### Fixed
- `sq run` now validates the pipeline before starting — bad checkpoint
  triggers and other config errors are reported upfront instead of crashing
  mid-run.
- `sq run --resume` on SDK runs no longer falls through to a missing CF
  command.
- Implicit resume now works regardless of pipeline name casing.

## [0.3.0] - 20260407

### Added
- `sq run <pipeline> <target>` — execute a named pipeline end-to-end. SDK
  mode runs autonomously; `--prompt-only` mode emits step-by-step
  instructions for manual execution inside Claude Code.
- `sq run --list` — show all available pipelines.
- `sq run --validate <pipeline>` — check pipeline config for errors without
  running.
- `sq run --dry-run <pipeline> <target>` — preview the execution plan.
- `sq run --status [latest|<run-id>]` — inspect a run's current state.
- `sq run --resume <run-id>` — continue a paused run from its checkpoint.
- `sq run --from <step>` — start execution from a named step (adoption).
- `--param key=value` — pass additional parameters to a pipeline at runtime.
- `--model` — override the model for the entire run.
- Pipelines pause automatically at checkpoints and can be resumed; keyboard
  interrupt also pauses with resume instructions.
- Built-in pipelines: `slice-lifecycle`, `review-only`,
  `implementation-only`, `design-batch`.
- Pipeline steps iterate over CF collections with `each:` — e.g. run a
  review loop over every unfinished slice.
- `/sq:run` slash command updated to drive prompt-only pipeline execution.

### Fixed
- Review files are now saved even on FAIL verdict (previously only saved on
  CONCERNS or better).
- Review terminal output no longer has excess indentation on headings.
- SDK reviews (Claude/Anthropic) no longer duplicate findings in output.

## [0.2.12] - 20260328

### Added
- Set `SQUADRON_APP_NAME` to tag your requests in OpenRouter traces and
  Langfuse dashboards.

## [0.2.11] - 20260328

### Added
- `sq review arch <index>` — review an architecture document on its own
  merits (no `--against` required). Accepts a bare initiative number as
  shorthand.
- Per-review-type default model config: `default_model_arch`,
  `default_model_slice`, `default_model_tasks`, `default_model_code`.
- `sq config unset <key>` — remove a config key, reverting to the default.

## [0.2.7]

### Added
- **[Experimental]** Codex provider — use OpenAI Codex as a review or
  dispatch provider. Requires the separate Codex SDK.
- `sq review code` now auto-detects language rules and injects them into the
  review prompt. Use `--rules-dir` to point at a custom rules directory or
  `--no-rules` to disable.
- `sq review code` diff is now scoped to the current slice branch
  automatically via merge-base detection.
- `-vvv` prints the full system prompt, user prompt, and injected rules to
  stderr, and saves a prompt log to `~/.config/squadron/logs/`.

## [0.2.6] - 20260325

### Fixed
- `default_model` in config now goes through alias resolution. Previously
  only `--model` on the CLI was resolved, causing UNKNOWN verdict when using
  a config default.

## [0.2.5] - 20260323

### Fixed
- `.env` file loading now looks in the current working directory only,
  instead of walking up the directory tree from the package install location.

## [0.2.4] - 20260323

### Added
- API keys are now loaded from a `.env` file in the current directory at
  startup.

## [0.2.3] - 20260323

### Added
- `sq models --verbose` displays cost tier, privacy, and notes alongside
  each model alias.

## [0.2.2] - 20260322

### Changed
- `sq model` and `sq models` merged into a single `sq models` command.

## [0.2.1] - 20260321

### Added
- README updates: model aliases, slice reviews, version info.

## [0.2.0] - 20260321

### Added
- Model alias registry — define short names like `haiku` or `minimax` in
  `~/.config/squadron/models.toml` and use them everywhere.
- `sq models` command to list available aliases.
- `--profile` flag on all `sq review` commands to choose the provider
  (sdk, openrouter, openai, gemini, local).
- User-customizable review templates from `~/.config/squadron/templates/`.
- File content and git diff injected into prompts for non-SDK reviews.

### Changed
- `review arch` renamed to `review slice`.

## [0.1.1] - 20260321

### Added
- `/sq:run-slice` slash command — runs the full slice lifecycle
  (design → tasks → implement → review) in one command.
- Bare number shorthand for review commands: `sq review slice 118`,
  `sq review tasks 118`. Review files are saved automatically when using
  the shorthand.

## [0.1.0] - 20260217

### Added
- Initial release published to PyPI as `squadron-ai`.
- `sq` CLI with agent management commands: `spawn`, `list`, `task`,
  `shutdown`.
- Review workflows: slice, tasks, and code reviews with built-in templates.
- Verbosity levels, persistent config, text colors, `--rules` flag.
- Providers: Claude SDK, OpenAI-compatible, OpenRouter, local models,
  Gemini-via-compatible.
- `sq auth login` / `sq auth status` for API key management.
- `sq install-commands` for Claude Code slash command setup.
- GitHub Actions CI and PyPI publishing on tag.
