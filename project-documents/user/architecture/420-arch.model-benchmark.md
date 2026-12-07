---
docType: architecture
archIndex: 420
component: model-benchmark
initiative: model-benchmark
project: squadron
parent: ../project-guides/001-initiative-plan.squadron.md
dependencies: [140, 300, 320, 400]
dateCreated: 20261104
dateUpdated: 20261207
status: not_started
---

# Architecture: Model Benchmark

## Overview

Squadron can say which producer config writes better slice designs and task breakdowns (slice 177: `sq replay`). It cannot say which config writes better code, which reviewer config catches more defects, or what effort level buys. Implementation was left out of replay because it needs the code built and tested in the sandbox, so `sq stats producers` has no implementation rows. Model choice for P6 and for code review is set by habit.

This component answers "does model X at effort Y do this job as well as model Z, and at what cost?" for implementation and review, using the project's own history as the benchmark. It has five capabilities:

- **Effort as a measured variable.** Every dispatch path sends effort when the alias carries it, and every run records the effort actually sent, or records that none was sent.
- **A fixed, versioned case set.** Cases drawn from completed work: fix commits first (the parent commit plus the issue text), completed slices second (the fork commit plus the slice design and task file).
- **Implementation replay.** A case is run per config in a history-free sandbox, and the result is graded by running the tests and checks there.
- **Scoring with repeated samples.** Objective signals first (hidden test, regressions, lint, type checks, 400 snapshot deltas), then normalized code-review findings, then the existing pairwise judge over slice-case diffs. Cost, turns and wall time sit beside them. Each config runs several times per case, and configs are compared on paired per-case differences.
- **Reviewer recall.** Real bugs that got past review and were fixed later are the cases. Each reviewer setup (one reviewer, several in parallel, with or without a comb pass) is scored on how many it finds.

**Scope.** The case record and case qualification, the implementation replay runner, the grader, the reviewer-recall harness, the new metrology record types, and the reports. Replay's start-point and sandbox machinery (177), the metrology store (320), snapshots and normalized review findings (400), and the pairwise judge with Bradley-Terry aggregation (177) are reused, not rebuilt.

**Motivation.** Implementation and code review are where most of the money goes. Choosing their models by impression costs real money in one direction and quality in the other, and the data to decide properly is already in git.

## Amendment (20261115)

PM decision after slices 420–426. The implementation replay stack is built and stays, with no further work on it: each data point costs dollars and hours and few cases qualify (squadron's own suite takes about 18 minutes a run), so its reports say "too few cases". The second half measures with what is cheap and already recorded: reviewer recall on real escaped bugs (430), a report over recorded pipeline runs (431), the same recall method on documents (432), and one answers table per category (433). Two rules follow. No task runs against squadron's own history or needs hours. Every measured run prints its cost bound first and stops at a cap.

Reviewer recall's sandbox holds the diff's head and its ancestry back to base, and nothing later; "one commit" describes the replay sandbox. (Slice 430 D7: `sq review code --diff <base>` needs a merge base. Fetching a commit brings its ancestors only, so the fix cannot be present.)

## Amendment (20261118)

Slice 434 lets production reviews use 430's recipes: the pipeline review step and `sq review` accept a recipe name in place of one model. This is the one place this component changes production behavior, and it is limited to the review path: the review action and its pre-run check, `sq review`, and the review file's frontmatter.

- **Code boundary.** Recipe code that both production and the benchmark use lives in `squadron/recipes/`. It imports `review/` and `metrology/`; `pipeline/`, `cli/` and `benchmark/` import it; it never imports `benchmark/`.
- **Cost rule.** A production recipe review is not a measured run. It prints no bound of its own. In a pipeline it is bounded as any review action is, by `pipeline.max_cost_usd` (947); a standalone `sq review` is uncapped, as it is for a single model. The rule that a measured run prints its bound and stops at its own cap still applies to every benchmark command.
- **Records.** Each recipe review writes one coarse record to the metrology store as a by-product, which 430's report, 431 and 433 read. "Measure, never gate" holds: nothing reads a benchmark result to choose a recipe.
- **Stage order.** In 430 and 434 a recipe's stages ran one after another, so durations recorded before [#372](https://github.com/ecorkran/squadron/issues/372) (0.24.41) are serial. Since then a recipe's reviewer chains run concurrently.

## Amendment (20261123)

The PM added slice 437 to the plan from a run of squadron's reviewers on a public code-review benchmark (`user/reference/review-recall-results/20261122-martian/RESULTS.md`). Results from a public benchmark may inform which review configuration ships: 437's recipe, its rules file and its test fixtures come from that run. The non-goal below still holds for this component's own case sets: cases for `sq benchmark` come from project history. The 20261122 comparison is two runs a side with no paired intervals, so it is weaker evidence than the comparison rule in the Overview asks for; 437's design says so.

## Amendment (20261129)

PM decision. The question "who writes better code" gets three slices, in this order: defect attribution from git history (427), task-group cases graded without hidden tests (428), and borrowed public cases (429). #376, the sonnet against opus-medium replay on nine slice cases, is closed: five cases ran in the sandbox, and fix-case qualification kept 1 of 108 candidates (`sq benchmark yield`, 20261129). Where this amendment and the text below disagree, this amendment holds.

- **The hidden test is dropped.** No case needs one, and the fairness rule, the hidden set and the hidden-test qualification and grading code are removed (428). The rule kept 1 fix candidate in 108; 75 were rejected because the fix's own test patches project code. A fix case and a task-group case are graded as a slice case is: the start commit's suite minus the superseded set, the checks, and the pairwise judge with the reference as a contestant. Fix cases are now judged pairwise. "Objective before opinion" still orders the report, but the suite and the checks are the only objective signals left, so the judge carries the comparison, reported with its own noise floor as that goal already requires.
- **Task-group cases.** A new case kind: the commit at a task file's `**Commit**:` marker. The start is its parent, the task is that group's text as it stood at the parent, and the reference is the commit.
- **Attribution from git.** 427 reads git only: fix commits are traced by blame to the commit that wrote the lines, and that commit's `Co-Authored-By` trailer names the model. It is observational, as 176's stats are: each model saw different work, so difficulty is a confound, and its report says so.
- **Public cases are allowed as a case kind.** 429 loads cases from a public set that is graded by each repository's own tests. The non-goal "No public or general-purpose benchmark" is withdrawn for that slice. Public cases are reported in their own table and never pooled with history cases. Squadron still publishes no benchmark.
- **A replay may leave the review loop on.** 429 runs each configuration twice per case, the producer alone and with the fix pipeline's review steps, because the writer with its loop is the configuration being compared. Every other replay still stops at the producer's committed tree.
- **435 widens the 20261118 limit on production reviews.** Beyond the review action, its pre-run check, `sq review` and the review file's frontmatter, slice 435 changes the review file's findings list and stage table, merges duplicate findings before the reviser receives them, adds one dedupe call to a review that uses it, and makes a recipe the default for a document's first review in `P4`, `P5`, `P45`, `P456` and `P56`. The production change stays on the review path. On the benchmark side it adds two columns to the real-work report and refuses these recipes in the case-set run and report.
- **438 is a pipeline change housed here.** Slice 438 (pause a design loop on a parent conflict) is in this plan for its index; the 140 and 180 bands are full. It changes the planning loop, not the benchmark: a loop key, a pause kind, run state and outcome, the CLI's pause output, and a ruling given to the reviews of the paused loop. The review-path limit above does not apply to it.
- **The 20261115 rules are lifted for 428 and 429.** Both are new work on the replay stack, and 428 runs against the projects' own history. The cost rule is unchanged: every measured run prints its bound first and stops at a cap.

## Amendment (20261202)

From slice 429's design, after its one-case trial passed.

- **429 adds a production pipeline.** The `fix` step takes an optional `review`, and a new `fix-reviewed` pipeline is that step followed by `implement`'s revise loop. `sq run fix` is unchanged. A `review` step that names no slice no longer needs Context Forge.
- **A public case's environment is its published image.** The producer still runs on the host in the scrubbed environment, on a one-commit copy of the image's tree, and runs the repository's tests in a container through a wrapper. The environment identity names the image.
- **Public cases are graded by the set's harness only.** No checks, snapshot, grading review or pairwise judge runs on them.

## Amendment (20261207)

PM decision. Slice 428 is replaced. The benchmark no longer qualifies cases or grades them against tests: writers are compared with each other. Where this amendment and the text below or above disagree, this amendment holds.

- **Cases are not filtered.** A completed slice is a case when git shows its design and task file at the start and a change to source code. The fairness rule, the hidden set, the regression signal and re-qualification are removed. Task-group cases are withdrawn.
- **The judge is the result.** A blind judge compares every writer's result with every other's and with the shipped code, in both orders. The suite, lint and type counts are measured and reported beside the ranking and remove nothing from it. "Objective before opinion" no longer orders the report.
- **A flawed case is kept.** Every writer gets the same case, so a flaw adds noise and no bias. A leak flag is reported beside a replay and does not remove it.
- **The check on the judge is the PM.** The judge quotes the lines behind each reason for its pick. The PM checks a sample of pairs from those reasons and excerpts, and the report prints the agreement.

From slice 428's design:

- **Fix cases are removed as a case kind.** A fix case was defined by its hidden test, and nothing is left that builds or grades one. The `fix` and `fix-reviewed` pipelines stay, and public cases still replay through them.
- **A slice replay leaves the review loop on and stops after it.** `sq run --until STEP` is a new run mode beside `--producer-only`. A slice replay runs `P6` through its revise loop and stops before DEVLOG, merge and summary. "Every other replay still stops at the producer's committed tree" (20261129) now holds for no case kind.
- **The shipped code is ranked.** It is a row in the ranking, where it was a reference line.
- **An over-size pair is not judged; its case is.** The rule that an oversized prompt excludes the whole case is withdrawn.
- **Leak detection decides nothing for slice cases.** Public cases keep their rule: a leaked public replay is not graded.
- **Re-qualification before a replay is removed for every kind,** with the case-drop record.
- **A case is its start commit and its task text.** "Cases are immutable and versioned" is amended: the hidden set, the superseded set and the grader commands are no longer part of a case's identity, because no test set is part of a case any more. Grader commands belong to the language adapter. (Slice 428 D2.)
- **A harness absence drops the replay's pairs, not the case.** (PM ruling, 20261207.) "Absent is not zero" is amended for slice cases: an absence the writer caused (crash, no commit, cost cap, blocked) forfeits its pairs as a loss. An absence the harness caused (environment failed, review failed, registration failed) skips that replay's pairs: no writer is charged or credited, and the case's other pairs are still judged.

## Design Goals

- **Compare configs on identical work.** Every config sees the same start commit, the same task text and the same environment. The case, not the config, is the unit of difficulty.

- **Objective before opinion.** A case's pass or fail comes from tests and tools that give the same answer every time. LLM signals (review findings, pairwise preference) are reported beside them with their own noise floors, never folded into them.

- **Cases come from real history.** Any cf project with fix commits or merged slices can be benchmarked on itself, with no curated dataset.

- **Results stay comparable over time.** A result names the case set version, the config (model, profile, effort sent, and the alias's `tool_use` and `max_output_tokens`; the alias name is for display only), the grader identity and the prompt identity, so a report compares only results that match, and flags the rest.

- **Spend is visible before it happens.** A benchmark run states its upper bound in dollars before any dispatch and stops at its own cap. Grading and judging run as separate commands with their own caps, so a benchmark's total is bounded by the sum of those caps.

## Architectural Principles

- **The answer stays out of reach, and a run that reaches for it is not graded.** A replay runs in 177's history-free sandbox: one commit, no refs to later history. The hidden test, the original fix and the original diff stay outside the sandbox until grading. Issue text is frozen into the case when it is created, so a later comment that describes the fix cannot leak in. The sandbox is a directory, not a jail, so leakage is this component's problem, not only #213's: the producer runs without GitHub credentials and with squadron's and the agent's config directories pointed away from the user's (no store, no memory). Its `PATH` puts the sandbox's own environment first and leaves out the user's tool installs, so a squadron case cannot run the installed, later `sq`. The producer transcript is scanned for reads of known leak paths (the user's checkout, installed site-packages, the package manager's cache, the store) and for `git` or `gh` calls against other repos. A run that trips the scan is recorded as leaked and not graded. Scanning cannot see file access inside scripts the model writes, so a clean run is recorded as "no leak detected", never as "not leaked".

- **The grader is not the producer, and the producer cannot change the grade.** The producer may run tests while it works. The grade comes from a separate step that runs after the producer finishes, in a fresh sandbox rebuilt from the start commit plus the producer's diff, with its own commands. It takes the producer's source, but the regression suite and the tool config come from the start commit, not the producer's tree. Tool config is restored by section, not by file, because one file often holds both: in `pyproject.toml` the `[tool.*]` tables (and any standalone `ruff.toml` or `pyrightconfig.json`) come from the start commit, while dependency and entry-point tables come from the producer. If the producer changed dependencies or the lockfile, the grader reinstalls and the run records that it did; the grader identity still names the start environment. The producer's own new tests run as a separate, reported signal. Edits the producer makes to existing tests or tool config, and inline suppressions it adds (`# noqa`, `# type: ignore`), are counted and reported, never silently honored. A producer's claim that tests pass is never evidence.

- **A case is qualified mechanically before it counts.** No case needs a person to look at it. A case enters the set only if the original work passes its own grade in the sandbox environment, and, for a fix case, its hidden test passes the fairness rule below. A case that fails qualification is recorded with the reason and excluded, never quietly kept. A qualification record names the environment identity it ran under; a benchmark run re-qualifies a case whose environment identity differs, and drops it with that reason if it no longer qualifies. The rules are written once per language adapter; nothing is maintained per project.

- **A hidden test must be fair to a different correct fix.** (Withdrawn 20261129: no case needs a hidden test. See the amendment.) A fix test qualifies only if all three hold:
  1. **Test-first.** At the parent it fails, and the failure does not come from a missing or renamed project symbol: no collection error, no `ImportError`, no `AttributeError` on a project module, no patch target that is not found. Those mean it uses names the fix added. A failed assertion, or an exception raised by project code (the crash the fix cures), qualifies.
  2. **Packaging boundary only.** It reaches project code only through what the project's packaging metadata already declares, as it stood at the parent: entry points and public exports (`[project.scripts]` and `__all__` in Python; `bin`, `exports` and `main` in `package.json`). For a CLI tool that means driving the CLI.
  3. **No patching project code.** Patching what lies outside the project (network, subprocess, model SDK, clock) is allowed. Patching the project's own code ties the test to where the original fix put its logic.

  A project whose packaging declares nothing usable yields no fix cases and still yields slice cases.

- **A case names its test sets explicitly, test by test.** The reference's diff against the start sorts every test it touched into two lists of individual tests (pytest node ids in Python), not files, because a fix usually adds one test function to an existing file. The **hidden set** is the tests a fix added or changed, plus fixtures it added to a `conftest.py`; a slice case has none. The **superseded set** is the existing tests the reference changed or deleted, because the old expectation was the bug or the old behavior went away. Superseded tests are left out of the regression count, so a correct replay is not charged for failing an assertion the reference also dropped. The language adapter injects the hidden tests and fixtures into the producer's tree without removing anything the producer wrote; a name clash with a producer test is recorded and the hidden test is renamed, not overwritten.

- **Replays run the production pipelines.** What is benchmarked is the prompt and step a real run uses, not a prompt that exists only for the benchmark. A replay runs a production pipeline's producer step and stops at the committed tree.

- **Cases are immutable and versioned.** A case is identified by its content (start commit, task text, hidden and superseded test sets, grader commands). Changing any of those makes a new case. A case set is a named, versioned list of case ids, and every result references the case and the set version it was run under.

- **Extend 320's store, don't fork it.** Cases, implementation replays, grades and reviewer-recall results are new record types in the metrology store, added the way 177 and 400 added theirs: optional sibling payloads, no migration, keyed on `ProjectId`. Records stay coarse, one per case run, because the store reads every file on every query. Diffs are stored as content-addressed sidecar files from the first replay record onward and referenced by hash, so the record format never has to move them later.

- **Absent is not zero.** A run with no grade records why, and the reason decides how it counts. A failure the config caused (the producer crashed, hit its cost cap, or committed nothing) is a fail for that config. A failure the harness caused (the environment did not resolve, the grader timed out, a leak was detected) drops that case from every config's comparison, so no config is charged or credited for it. Reports count both kinds. Effort that was not sent is recorded as not sent, not as the alias's value.

- **Breakdown, not a score.** Pass rate, regressions, check deltas, review findings, pairwise strength, cost, turns and time are reported side by side with n and paired intervals. No weighted composite is computed, which is 400's rule applied here.

- **Measure, never gate.** Benchmark results inform which aliases the PM configures. No pipeline reads them to pick a model or pass a step.

## Current State

- **Replay (177).** `sq replay run/judge/report` regenerates a slice design or task breakdown per config in a history-free sandbox under `~/.config/squadron/replays/`, registered as a temporary cf project, and runs `P4` or `P5` as an `sq run` subprocess. It records `producer_replay` and `pairwise_judgment` records, and reports Bradley-Terry strength, rounds-to-accept, cost and time. Design and tasks only: nothing in the sandbox installs dependencies or runs tests.
- **Observed stats (176).** `sq stats producers` reports per-config outcomes from runs that already happened. Each config saw different slices, so difficulty is a confound. No implementation rows.
- **Effort.** Effort lives only on `models.toml` aliases. The SDK pipeline session sends it since 0.24.19 (#216). One-shot runners record what they sent (`effort_sent`). Whether every dispatch path sends it, and records it, has not been checked as a whole.
- **Static measurement (400).** Complete. Snapshots of any commit (length, lint, types, complexity, duplication, coverage), code-review findings normalized to the audit vocabulary and ingested, durable slice-range records (fork and landing commits), and rollup reports.
- **Noise floor (320, 323).** Repeated audit runs give a per-category noise floor that before/after deltas are reported against.
- **Implementation pipelines.** `P6` and `implement` run the implementation step, a task close-out, a code-review loop, a DEVLOG step and a merge. They need a slice with a design and task file. Fixes are done interactively, so there is no fix pipeline to replay.
- **Fix tests in squadron's history.** Of 51 commits marked `Fixes #`, 46 add tests. A rough grep finds mocking or monkeypatching in 23 of those and private-looking names in 37. Most fix tests are tied to how the original fix was written, so the fairness rule will keep a minority of them.
- **Containment.** The bash tool on OpenAI-compatible models can reach anything the user can (#213). Claude SDK sessions use Claude Code's own tool controls. A replay sandbox is a separate directory, not an OS jail.
- **Cost cap (947).** `pipeline.max_cost_usd` bounds one pipeline run.

## Envisioned State

A case set is built from a project's history. Fix cases come from commits that close an issue and add a test: the parent is the start, the issue text is the task, and the test added by the fix is hidden. Slice cases come from 400's slice-range records: the fork commit is the start, the design and task file at the fork are the task, and the landing commit is the reference. Every candidate is qualified in a sandbox before it joins the set, and fix candidates are checked against the fairness rule. The set is versioned, and qualification records explain every case that was dropped, so the yield per project and per reason is a report, not a guess.

A new production pipeline, `sq run fix <issue>`, implements a fix from an issue following the guide's fix rule: a failing test, the change, the gates, a commit. It is useful on its own, and it is what fix cases replay. Fix-case results therefore measure this pipeline's prompt, not the interactive way fixes are made today. The `implement` step cannot stand in for it: it needs a slice with a design and task file, and a fix has neither.

A benchmark run takes a case set, a list of configs and a sample count. For each case, config and sample, it opens a sandbox at the start commit, resolves the environment, and runs the producer step of the production pipeline for that case kind: the `implement` step from `P6` for a slice case, with its usual phase 6 prompt, and the `fix` pipeline for a fix case. `P6` is canonical; `implement.yaml` carries the same step and differs only in its review model. The replay stops at the producer's committed tree: no task close-out, no review loop, no DEVLOG, no merge, no summary. The review is left out because it mixes the reviewer into the producer's result, and that includes the review the `implement` step carries on itself (`review: { template: code, ... }`, which expands to a review and a checkpoint before the commit). A replay runs the step with its embedded review stripped: same prompt, same dispatch, same commit, no review action and no verdict on the commit. Review happens once, in grading, under a fixed config. It then hands the tree to the grader. The grader applies the hidden set (fix cases), runs the start commit's suite minus the superseded set and the producer's new tests as separate signals, runs lint and type checks under the start commit's tool config, takes a 400 snapshot, and runs a fixed code-review config whose findings are normalized the same way 400 ingests them. One record per case run holds the producer outcome, the grade, usage, a reference to the diff and the identities that make it comparable.

For slice cases, the pairwise judge from 177 compares diffs from the same case, with the reference diff as a contestant, and Bradley-Terry ranks configs across cases. Fix cases are not judged pairwise: the hidden test already gives them an objective grade. Every diff the judge sees is normalized first: DEVLOG, CHANGELOG, task files, review files and slice documents are dropped. The reference still includes whatever its own review loop fixed, so it is reported as a reference line, not ranked as a config.

Reports put the objective grade first, then review findings and pairwise strength, with cost, turns and time beside them, all per config with n. Configs run on the same cases, so two configs are compared on paired per-case differences: each config's samples on a case reduce to one value (the pass fraction for the objective grade), and the paired bootstrap interval is taken over cases; a pair whose interval spans zero is shown as not distinguishable, not ranked. 320's noise floor applies to the LLM signals (review finding counts), not to pass rates.

Reviewer recall runs separately. A real-bug case is a merged diff with the bugs a later fix commit or issue proved real. Each reviewer setup reviews it several times in a history-free sandbox at the diff's head, and its findings are matched to the known bugs to give recall, plus the count of findings that matched nothing.

Effort is part of every config's identity as sent, so "sonnet at high" and "sonnet at xhigh" are two rows only when the effort really differed on the wire.

## Technical Considerations

- **Fix-case yield.** The plan rules out a slice's own tests as hidden tests because they are coupled to that implementation. Most fix tests are coupled the same way: the test for the 0.24.20 summary fix (commit ebd45f3f) patches an internal function by its module path, and the #291 test mocks the pipeline. The fairness rule excludes those, so squadron alone may yield few fix cases. The fix-cases slice therefore ends at a yield report. If yield is too low, fix cases are pooled from other cf projects' history, or the benchmark leans on slice cases. That choice is made on measured yield.

- **Checking the fairness rule.** Each rule needs a language-specific check: reading entry points and exports from packaging metadata at the parent, tracing which project names a test reaches, telling a patch of project code from a patch of a dependency, and telling an assertion failure from a collection or import error. Re-exports and dynamic imports blur the boundary trace. Where a check cannot decide, the case is excluded with that reason, never admitted.

- **Rejected: perturbation checks.** Renaming private symbols in the fix and checking whether the hidden test survives catches tests that use private names, but not tests tied to where the fix lives, such as a test that calls a public helper directly when a different correct fix puts the logic elsewhere. The boundary rule catches both.

- **Grading slice cases.** With no hidden test, a slice case is graded on regressions in the existing suite, check and snapshot deltas, review findings and the pairwise judge against the reference diff. That is weaker evidence than a fix case, and reports have to keep the two case kinds in separate tables.

- **The environment.** Grading needs dependencies installed in the sandbox, which means network access and running the project's install step on code from history. A lockfile that no longer resolves disqualifies the case. Environment identity (lockfile hash, tool versions) is part of the grader identity. Tests that read the developer's environment (refs, timezone, default branch) give different results in a sandbox; qualification at the reference commit catches them, but only if it runs in the same environment the replays use.

- **Containment.** A replay runs model-written code and installs dependencies. It runs at the same trust level as `P6` does today, in a throwaway directory instead of the real repo. OS sandboxing for safety is #213's problem; if #213 lands, replays should use it. Leak detection and the scrubbed producer environment (see principles) are this component's, because they decide whether a result is valid. Whether the agent's auth still works with its config directory redirected is checked in the fix-cases slice, which builds the sandbox environment, so a no surfaces before replay is built on it. Redirecting also drops user-level instructions, and the sandbox carries the project's instruction files as of the start commit, so prompt identity records the instruction files in effect.

- **Stopping a production pipeline at the producer step.** Replays must run the same `implement` step and prompt as `P6`, and the same `fix` pipeline as production, without forking copies that drift. Pipelines today are standalone YAML with no way to reference another pipeline's step, and no run mode stops after a step, so this needs a new executor capability: a `sq run` producer-only mode that runs only the pipeline's producer step (`implement` in `P6`), without its embedded review, commits, and stops. The flag's name and how it reports the stop are slice details; a copied step or prompt is not an option.

- **The fix pipeline in a sandbox.** In production, `sq run fix` commits to the target. In a replay the target is the sandbox's own branch, and the pipeline must not need GitHub access: the frozen issue text is passed in rather than fetched.

- **Cost.** One benchmark is cases × configs × samples implementation runs, each with tool turns, plus a grading review each, plus pairwise judge calls on slice cases that grow with the square of contestants per case. A benchmark refuses to start unless a per-pipeline cap (`pipeline.max_cost_usd`, which defaults to no cap) and a run-level cap are both set. Before any dispatch the run states a dollar bound: replays at cases × configs × samples × the per-pipeline cap, and states that bound before any dispatch. Grading and judging are separate commands, each with its own cap and a bound estimated from observed costs of those calls in the store; the benchmark's total is the sum of the caps. The run-level cap is checked between dispatches, so a pipeline already running can overshoot it by up to one per-pipeline cap; the stated bound includes that. When the cap is hit, it stops dispatching, keeps every record already written, marks the run partial, and reports only cases that completed under every config. Fix cases first because they are the cheapest objective unit.

- **Sample count.** Implementation runs vary more than design drafts. The paired statistic sets how many samples and cases it takes to separate two configs, and so what a benchmark costs. That number is not known until measured; the replay slice measures it on a small run before any large one.

- **The grading reviewer is unmeasured until reviewer recall runs.** Replay and grading use a fixed code-review config before anything shows that config finds defects. Until recall data exists for the grading config, reports flag the review-finding columns as coming from an unmeasured reviewer.

- **Diffs for the judge.** Implementation diffs can be far larger than a slice design. The judge compares diffs within one case, with the task text. Diffs above the judge's context need a stated rule (excluded and counted, or judged on a bounded view), not silent truncation.

- **Known bugs as ground truth.** A bug counts only when a later commit or issue shows it was real. Mining finds many false cases, so each case is checked against a validity rule. How a finding is matched to a known bug is a slice decision. A loose matcher inflates recall; a strict one deflates it. (Amended 20261115: planted defects were dropped. They measure synthetic mutations in a no-tools review and needed a mutation engine, while the hand-run real-bug benchmark gave answers at cents per review.)

- **Record size and count.** Diffs live in content-addressed sidecar files from the start, so records stay small. Normalized review findings stay inline; they are short. 400's coarse-record rule still holds.

## Anticipated Slices

Exploratory. The fix-case path is the keystone: it is the cheapest objective unit and proves the sandbox, environment and grader.

- **Effort audit across dispatch paths.** Every path sends the alias's effort or records that it could not, and every usage record carries effort sent. Small, and a precondition for effort rows meaning anything.
- **Fix cases and qualification (keystone).** Case record, candidate discovery from fix commits, frozen issue text, sandbox environment resolution (including whether agent auth survives the redirected config directory), qualification including the fairness rule for Python, versioned case sets, and the yield report. Qualification runs the reference grade and the parent's test-first check several times; tests that disagree go on a per-case exclusion list that is part of the case's content identity. The yield report states whether the qualified count can separate two configs under the paired statistic, and that answer decides whether fix cases are pooled across projects or slice cases move ahead of fix-case replay.
- **Fix pipeline.** `sq run fix <issue>` as a production pipeline, runnable in a sandbox with frozen issue text.
- **Implementation replay and grading.** The `sq run` producer-only mode, running the producer step of `P6` and `fix` in the sandbox, the scrubbed producer environment and leak scan, the grader (hidden set, pinned suite and tool config, checks, snapshot, fixed review), repeated samples, the replay record with diff sidecars, the run-level dollar cap, and the paired report. Resume: a rerun of the same benchmark skips (case, config, sample) runs that already have records, detects orphaned sandboxes, and marks an interrupted run as such.
- **Slice cases.** Cases from 400 slice ranges, grading without a hidden test, diff normalization, pairwise judging over diffs with the reference as a reference line.
- **Reviewer recall.** Real-bug cases, the matching rule, compound reviewer setups (fan-out, pool, comb), and a recall report per setup.
- **Reports from recorded work.** An implementation report over pipeline run records, and one answers table per category.

## Non-Goals

- **No public or general-purpose benchmark.** Cases come from the project's own history. (Amended 20261129: slice 429 may load cases from a public set. Squadron still publishes none.)
- **No curated input and expected-output datasets.** 300's non-goal stands. Real-bug cases (430, 432) are records of history, not curated expected outputs: the ground truth is a fix commit or issue.
- **No slice tests as hidden tests.** They are coupled to the original implementation.
- **No per-case human review, and no per-project boundary declaration.** Qualification is mechanical and reads only what projects already maintain.
- **No automatic model selection.** Results inform the PM's alias configuration; nothing reads them at run time.
- **No composite score.**
- **No OS sandbox.** That is #213.
- **No concurrent replays.** Configs and samples run one after another, as in 177 (#146 covers concurrency).

## Related Work

- **Initiative 140 (Pipeline Foundation)**: slices 176 and 177 provide observed producer stats, replay start points, the history-free sandbox, the subprocess runner, the pairwise judge, Bradley-Terry aggregation and prompt identity. See [177-slice.producer-replay-and-pairwise-judging.md](../slices/177-slice.producer-replay-and-pairwise-judging.md) and [140-arch.pipeline-foundation.md](140-arch.pipeline-foundation.md).
- **Initiative 300 (LLM-as-Judge Scoring)**: the code review template and judge conventions the grader reuses. Gating stays there. See [300-arch.eval-actions-llm-as-judge-scoring.md](300-arch.eval-actions-llm-as-judge-scoring.md).
- **Initiative 320 (Judge Calibration & Quality Metrology)**: the store, `ProjectId`, and the noise-floor method. See [320-arch.judge-calibration-quality-metrology.md](320-arch.judge-calibration-quality-metrology.md).
- **Initiative 400 (Code Quality Measurement)**: snapshots of any commit, normalized review findings and slice-range records. See [400-arch.code-quality-measurement.md](400-arch.code-quality-measurement.md).
- **Slice 947**: the `pipeline.max_cost_usd` cap each implementation run executes under.
- **Issues**: [#216](https://github.com/ecorkran/squadron/issues/216) (effort on the SDK session path, fixed in 0.24.19), [#213](https://github.com/ecorkran/squadron/issues/213) (OS sandbox for the bash tool), [#146](https://github.com/ecorkran/squadron/issues/146) (concurrency), [#210](https://github.com/ecorkran/squadron/issues/210) (producer effectiveness, origin of replay).
- **Initiative plan**: [001-initiative-plan.squadron.md](../project-guides/001-initiative-plan.squadron.md), entry 15.
