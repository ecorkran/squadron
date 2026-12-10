---
docType: slice-design
slice: head-to-head-slice-comparison
project: squadron
parent: user/architecture/420-slices.model-benchmark.md
dependencies:
- 421
- 424
- 426
- 429
interfaces: []
dateCreated: 20261207
dateUpdated: 20261209
status: complete
turns: 83
promptTokens: 10597208
cachedTokens: 10184153
cacheWriteTokens: 412915
completionTokens: 107179
durationSeconds: 1314.9
costUsd: 14.895697
usageRounds: 3
pricedRounds: 3
usageByModel:
  claude-fable-5-2:
    rounds: 3
    costUsd: 14.895697000000002
    completionTokens: 107179
revision_number: 2
---

# Slice Design: head-to-head-slice-comparison

## Overview

The benchmark stops qualifying cases and stops grading them against tests. Every writer model builds the same completed slice from the design and task file as they stood at the slice's start, through `P6` with its review and revise steps on. A blind judge then compares the results in pairs, in both orders, with the code that was actually shipped as one more contestant. The judge gives up to five reasons for each pick and quotes the lines behind them. The Project Manager checks a sample of pairs from those reasons, and the report prints how often the PM agreed.

The slice deletes more than it adds. Hidden-test discovery, the fairness rule, both qualification stacks, re-qualification before a replay, the regression grade and the leak scan's power to remove a replay all go. What is added is a git-only case builder that reads several projects, a replay arm for `P6` with review, four judge changes, a command for the PM to check the judge and a new report.

## Value

User-facing. The PM gets a ranking of writer models on slice-sized work from their own projects, each writer's win rate against what was shipped, and what the review loop changed for each writer. A month of filtered cases produced no such answer (slice plan, entry 428, "Why").

## Technical Scope

Included:

- `sq benchmark slice-cases build --repo A --repo B`: no model call and no sandbox, several projects, one case set.
- `sq benchmark slice-cases sample`: a seeded sample of a set, written as a new set.
- `sq run --until STEP`.
- A review-loop arm for slice cases on `sq benchmark run`, with `--repo` repeatable.
- Judge changes: pairs against the shipped code and before-review against after-review, forfeits and skips per pair, the over-size rule per pair, refusal when the judge is a writer.
- `sq benchmark judge-check`: the PM checks a sample of the judge's picks from its quoted reasons.
- `sq benchmark grade` reduced to measuring counts.
- `sq benchmark report` for a slice benchmark: the head-to-head report.
- `sq benchmark prune-legacy`: removes stored records the new code cannot load.
- The deletions listed under Migration Plan.
- The first ranking run, a pilot (5 slices, 2 writers, 1 sample). The 15-slice, four-writer ranking is out of scope; the PM decides on it after reading the pilot.

Excluded: writers that are not Claude models, task-group cases, concurrent replays, projects that are not Python, and any change to public cases (429) beyond the shared code they touch.

## Dependencies

### Prerequisites

- 421 (sandbox, scrubbed environment, suite runner), 424 (replay runner, records, caps), 426 (slice-case runner, diff normalization, diff judge), 429 (replay arms, `ReviewLoopOutcome`, the reviewer check). All complete.
- 403's `record_slice_ranges` and 177's `judge_pair`, `combine` and Bradley-Terry fit.

### Interfaces Required

- `metrology.slice_range.record_slice_ranges(indices, repo_root, target, store, project_id)`.
- `CaseKindRunner` (424 D5), `ReplayArm` and `ReviewLoopOutcome` (429 D7).
- `diff_normalize.normalize`, `diff_pairs`, `diff_judge`, `JudgeBudget` (426).
- `paired_stats.bootstrap_mean_interval` (425 D14).
- The metrology store is resolved from the directory the command runs in (`resolve_store_dir`), not from a case's repo (D12), so one case set can hold cases of several projects with no store change.

## Architecture

### Component Structure

```
cli/commands/
  benchmark_slice.py        build (rewritten), sample (new)
  benchmark_run.py          --repo repeatable
  benchmark_grade.py        report builds the head-to-head report
  benchmark_judge.py        writer refusal; judge-check mounted beside it
  benchmark_judge_check.py  new
  benchmark_prune.py        new
  run.py                    --until
benchmark/
  slice_case_build.py       rewritten: git only, no qualification
  slice_runner.py           review-loop arm, no requalify
  replay_one.py             pause loop by checkpoint kind, no requalify, first-review diff
  replay_outcome.py         exhausted revise loop is `committed`
  replay_records.py         leak is a flag
  public_runner.py          no requalify; the reviewer helpers move out
  public_import.py          builds cases without the test-set fields
  public_grade_plan.py, report_public.py   read replay.leak
  python_tree_files.py      kept: grader commands from the tree; holds HarnessFailure
  grade_one.py, grade_prepare.py, grade_checks.py, grade_services.py, grade_plan.py, grade_runner.py
                            no hidden or regression step
  grade_matrix.py           row keys only
  report_rows.py            formatting helpers only
  replay_review_loop.py     the reviewer helpers and LoopReviewer, by pipeline name
  public_run_checks.py      check_loop_reviewer resolves per pipeline
  case_repos.py             new: project id -> checkout, from --repo
  diff_pairs.py             three pair kinds, forfeits per pair
  diff_judge.py / _plan.py  over-size per pair, no harness-absent refusal
  judge_check.py            new: sample, present, record
  judge_reasons.py          new: parse reasons, look up quotes
  h2h_report.py             new: the head-to-head report (models, build, render)
  legacy_prune.py           new
pipeline/
  until.py                  new: the definition transform for --until
  control_params.py         reserved key for --until
metrology/
  benchmark_models.py       BenchmarkCase without the test-set fields
  grade_models.py           GradeResult per D9
  slice_case_models.py      OverSizePair replaces OverSizeCase; JudgeCheck
```

### Data Flow

```
slice-cases build --repo A --repo B --set all
  per repo: list design files at the target -> indices -> record_slice_ranges
            first landing -> design + task files at fork? code change? -> BenchmarkCase
  -> one case set (no model call, no sandbox)

slice-cases sample --from all --set first15 --count 15 --seed 1

benchmark run --set first15 --model sonnet --model opus --model fable --model haiku --repo A --repo B
  per (case, writer): sandbox at fork of the case's repo
    sq run P6 <index> -m <writer> --until revise-code
    record: final diff, first-review diff, review loop summary, leak result (a flag)

benchmark grade <id> --repo A --repo B       suite, lint and type counts per result
benchmark judge <id> --repo A --repo B       pairs, both orders
benchmark judge-check <id> --count N --seed S   the PM checks a sample of picks
benchmark report <id>                        ranking and what sits beside it
```

### State Management

All state is records in the metrology store and diffs in the content-addressed sidecars. New or changed records: `BenchmarkCase` (fields removed), `ImplementationReplay` (two optional fields), `OverSizePair`, `JudgeCheck`, `DiffJudgment` (reasons), `BenchmarkRun` (`case_drops` removed), `GradeResult` (fields removed and added). No record is migrated; records of the old shapes are removed by `prune-legacy` (D3).

## Technical Decisions

### D1 — A case is a slice with a design, a task file and a code change; git decides
Status: decided

- `slice_case_build` keeps three checks, all read from git at fixed shas: a design file at the fork, a task file at the fork, and at least one changed path in `fork..tip` that diff normalization keeps. A slice that fails one is printed with the reason and is not a case.
- Removed rejections: `multiple_landings` (the first landing is used), `branch_contains_merges`, `no_slice_plan_at_fork` and `no_regression_signal`. A merge landing's fork is the merge base of the target and the tip, so `fork..tip` holds only the branch's work even when the target was merged into the branch. A slice no plan lists at its fork fails cf registration in every writer's replay before any model call. That is a harness absence, so its pairs are skipped (D14) and no row, `shipped` included, is scored on that case.
- The build finds the slice indexes itself: the design files under `project-documents/user/slices/` (archive included) at the repo's target ref, then `record_slice_ranges` for those indexes. The target is each repo's own `load_context(repo).target`, as `sq metrology slice-ranges` reads it. A slice with no landing is printed with 403's reason.
- No `SliceQualification` is written. The build prints one line per slice and a count per outcome; rerunning it costs seconds and gives the same case ids.
- The set version is written once, after every repo's build has finished. A git call that does not answer stops the build with an error and no set version is written. Cases already written stay in the store, in no set.
- Code facts: `no_slice_plan_at_fork` is raised by `slice_task.task_text_at`; that check is removed there with `_plan_lists`. `no_regression_signal` is defined in `metrology/slice_case_models.py` and used only by `slice_qualify_run` (deleted). The build does not use `slice_discovery.discover`; it is deleted with its result types. `parse_source_ref` is defined in `slice_qualify_run.py` today and moves into `slice_case_build.py`.

### D2 — `BenchmarkCase` loses the test-set fields and the case id formula does not change
Status: decided

- `hidden_tests`, `hidden_fixtures`, `superseded_tests`, `excluded_tests` and `grader_commands` are removed from the model. The canonical identity still hashes those five keys as empty lists.
- Why: every stored public case (429) has all five empty, so its id, its sets, replays and grades stay valid. Changing the formula would orphan the public benchmark's paid results for no gain.
- Stored fix cases and 426's slice cases have non-empty values, so their stored id no longer matches and they fail validation on read. D3 removes them.
- Grader commands are resolved by the adapter from the tree being measured (D9), where they were stored on the case before.
- This departs from the architecture's "Cases are immutable and versioned" (`420-arch.model-benchmark.md`), which lists the superseded set and the grader commands as identity content; the 20261207 amendment withdrew only the hidden set. Proposed edit to that line, for the Project Manager: "A case is identified by its content (start commit, task text). Grader commands are read from the tree being measured."
- Rejected: an identity version field. It would need a migration for public cases, and nothing reads a version.
- Fixture: no stored public case JSON from 0.25.2 exists in the repo. Task 2 writes one from tag `v0.25.2` to `tests/metrology/fixtures/public_case_v0_25_2.json`; the tests check it against the current model.

### D3 — `sq benchmark prune-legacy` removes what no longer loads
Status: decided

- Legacy records: `fix_qualification`, `slice_qualification`, `over_size_case` and `sample_size_estimate` (their models are deleted); every `benchmark_case` whose stored id fails the check (all fix cases, all 426 slice cases); and reference and implementation grades from `grade_one` (the `GradeResult` shape changes, D9). Public grades are another record type and are untouched.
- Dependent records, each found by what it names itself: a case-set version that lists a case id no loadable case has; a benchmark run whose set version is missing or is such a version; a replay, grade, diff judgment or over-size record whose case is not loadable or whose benchmark run is missing. No test depends on what an earlier pass deleted, so a rerun after a kill at any point finishes the job.
- `sq benchmark prune-legacy` prints the count per record type and deletes nothing. `--yes` deletes them. It reads the raw envelope (record type and ids), not the deleted models, and the legacy type names are constants in `legacy_prune.py` only.
- Diff sidecars are left: they are content-addressed and nothing lists them.
- Legacy grade: a `reference_grade` or `implementation_grade` whose raw `grader.grader_version` is below `GRADER_VERSION`, which D9 raises to 3. Absence-only grades of the old version are legacy too.

### D4 — Fix cases are removed as a case kind
Status: decided

- A fix case was defined by its hidden test. With discovery, the fairness rule, injection and hidden grading deleted, nothing builds, qualifies or grades one, and qualification had kept 1 of 108.
- Removed: `CaseKind.FIX`, `FixCaseRunner`, `sq benchmark fix-cases` and `sq benchmark yield`, the fix table of the report, and the fix branch of the leak-rule source. `FixPipelineDriver` stays (public cases use it), and so do the `fix` and `fix-reviewed` pipelines.
- Rejected: unfiltered fix cases judged pairwise. No success criterion asks for them, and a fix diff is small enough that a judge separates little.

### D5 — Slice cases replay `P6` through the revise loop, by `sq run --until`
Status: decided

- `sq run --until STEP` runs a pipeline's top-level steps up to and including the named step and stops. The value is kept in the run's params under a new reserved key, `RUN_UNTIL` in `control_params.RESERVED_PARAMS`, so a resume keeps the stop, as `--producer-only` does, and `-p` cannot set it. A name that is not a top-level step, or `--until` with `--producer-only`, is refused before anything runs.
- The slice runner runs `sq run P6 <index> -m <writer> --until revise-code --max-cost <cap> --run-id <id> --no-pause-hook`. The step name is one constant beside `SLICE_PIPELINE`. That is branch enter, implement with its review, close-out, and the revise loop. `P6`'s `branch: enter` owns the slice branch: the runner no longer checks it out. The runner keeps only the base branch it creates when the sandbox is detached (`BASE_BRANCH_PREFIX`), which is the target `branch: enter` forks from. DEVLOG, merge and summary do not run: they change no code and their cost is not the writer's.
- Slice cases have one arm, `review_loop`. The record id carries the arm suffix, so 426's producer-only slice replays (pruned by D3) can never be mistaken for these.
- The reviewer is `P6`'s `review-model` default, the gate production runs, so the runner's command line names no reviewer. Today that is the recipe `haiku-line-pass`. `ReviewLoopOutcome` records a recipe as 429's public replays do: the alias is the recipe's name and the model is its reviewers' models joined, both from `resolve_loop_reviewer`, not from the first review call's metadata; `effort_sent` is `None` for a recipe. `resolve_loop_reviewer` and `refuse_changed_reviewer` take the pipeline name and move to `replay_review_loop` with `LoopReviewer`, `MODEL_JOIN` and the classifier type, so `public_runner` imports them and no cycle forms. `check_loop_reviewer` resolves the reviewer from the pipeline of the benchmark's case kind (`P6` for slice cases, `fix-reviewed` for public), not always `fix-reviewed`. A benchmark keeps one reviewer.
- Pauses are told apart by the checkpoint kind `run_outcome` computes (`CheckpointKind`), never by text. `replay_one`'s pause loop tests that kind where it tests `awaits_human` today, which misses a writer's question. `agent_question` and `awaits_human` get the standing answer. `loop_exhausted` is not answered and ends the replay; `classify` checks it before the run status, so with commits on the branch the outcome is `committed` (today a paused run falls through to `producer_failed`), with the loop's last verdict in `review_loop`. `usage_limit` is not answered either: the replay ends with the new outcome `usage_limit`, a harness absence (D14), and the run stops there, printing `resets_at`; `run --retry-harness` runs it again. Every other kind is classified as today.
- Rejected: full `P6` with `merge=false` (pays for a DEVLOG and a summary per replay); a copied pipeline (424 forbids it).
- Code facts: the classifier is `replay_outcome.classify_producer_run`. `RequalifyCache` is in `replay_deps.py`. `P6`'s top-level step names are `branch-0`, `implement-1`, `close-out`, `revise-code`, `devlog-4`, `branch-5`, `summary-6` (unnamed steps are `{type}-{index}`); walkthrough step 4's plan lists the first four.
- `--until` is applied at every place `run.py` loads a definition, as the producer-only transform is: `narrow_for_params` on resume and in `_run_pipeline`/`_run_pipeline_sdk`, `apply_producer_only` on the dry-run, prompt-only and standard paths.
- The kind of a paused state comes from a new public `run_outcome.checkpoint_kind(state)`, and its reset time from `run_outcome.usage_limit_resets_at(state)`; `classify_producer_run` calls them itself. A usage-limit replay's `failure_detail` holds the reset time; the run stops `partial` (exit `EXIT_PARTIAL`) and `run --retry-harness` runs the replay again.
- Public replays record their reviewer as today (alias from the `review-model` param, model from the first review call). Slice replays pass the resolved `LoopReviewer` (which gains `recipe: bool`) to `classify_producer_run`, and `review_loop_outcome` takes its alias and model from it, with `effort_sent` `None` for a recipe. `RunServices.loop_reviewer` takes the case kind; the slice runner resolves from `P6` with the same loader, classifier and config resolver the public runner gets.

### D6 — The tree the first review read is stored on the replay
Status: decided

- In `P6` the implement step runs dispatch, review, then commit, so after that step's commit action HEAD holds what the first review read, plus the review file, which normalization drops.
- `ImplementationReplay` gains `first_review_commit_sha: str | None` and `first_review_diff: DiffRef | None`, both `None` by default. The slice runner's classification reads the existing `sha` output of the implement step's last commit action that committed, and `replay_one` stores `start..that sha` as a sidecar while the sandbox exists.
- When the state has no such `sha`, both fields stay `None`, a WARNING is logged, and the replay has no before-review result.

### D7 — Re-qualification, case drops and the leak disqualifier are deleted
Status: decided

- `CaseKindRunner.requalify`, the `Requalification` union, `RequalifyCache`, `_requalified` and `CaseDrop` are removed. `BenchmarkRun.case_drops` is removed from the model; stored runs carry it as an ignored extra field. The public runner's gold-patch requalification goes with the protocol method; a public case whose image no longer builds already ends as `environment_failed`. This changes one public result: a case whose gold patch no longer passes under a changed environment was dropped before its replay and is now replayed and graded. The amendment removes re-qualification for every kind; qualification at import (`public_import`) and the stored `PublicQualification` records are unchanged.
- `absence_and_detail` no longer turns a leak verdict into a harness absence. The verdict and hits stay on the record. The report prints a flag beside the replay, and `scan_unavailable` prints as its own flag.
- Public cases keep their rule by a check in their own planner: `public_grade_plan.is_gradable` and `report_public._classify` read `replay.leak` directly where they read the absence class today. The leak rule's results do not change.
- Code fact: `absence_and_detail` is in `replay_records.py`.

### D8 — Judge pairs, forfeits, over-size and the writer refusal
Status: decided

- Contestants per case: each writer's final result, the shipped code (`reference:<tip sha>`), and each writer's before-review result (`<replay id>@first-review`).
- Pairs, in this fixed order: every two writers' final results, sample-matched; each final result against the shipped code; each replay's before-review result against its own final result. An absent replay, or one with no before-review result (D6), has no before/after pair; the report counts the second as "unknown". A before/after pair whose two normalized diffs are identical is "unchanged": no call and no record. `judge` and the report both find it by comparing the two stored diffs after normalization.
- An absent replay makes no judge call and affects its own pairs only; the case's other pairs are judged. A writer-caused absence forfeits its pairs, a harness-caused absence skips them (D14). "Forfeit" means only this: a pair lost by a writer-caused absence, stored as today's forfeit `DiffJudgment`. `case_judgeable` and the `harness_absent` case list are deleted. A forfeit against a present side is a loss, and two writer-caused absences in one pair are a `TIE` forfeit, both as today. A pair with a harness-absent side is skipped whatever the other side is.
- Over-size is per pair. A pair whose prompt exceeds `benchmark.judge_max_prompt_chars` is not judged and is recorded as an `OverSizePair` (benchmark, case, both refs, judge, prompt length, limit). The case's other pairs are judged. Nothing is shortened. A pair counts as over size only while it has no `DiffJudgment`, so raising the limit and rerunning judges it.
- A pair's outcome is 177's `combine` of its two calls. `INCONSISTENT` (the two orders pick different results, neither a tie) is what "disagree" means: it counts as a tie (0.5 each) in every score, and its share of the pairs with two valid picks is the judge's noise. A win in one order and a tie in the other is a `TIE`, not a disagreement. `INVALID` (a call with no parsable pick) is in no score and not in the noise share; the report counts such pairs.
- `judge` refuses to start when the judge's resolved model id equals any writer config's model id in the benchmark run, naming both aliases. The first ranking's judge is `sol-r` (GPT through OpenRouter), which is not a Claude model.
- The packaged prompt `pairwise-diff-judge.md` is revised: the judge gives its pick and up to five reasons, and each reason names one concrete difference and quotes the lines from each side that show it. The reply format is a `REASON n:` line, an `A:` block and a `B:` block of quoted lines per reason, then the final `WINNER:` line as today. The new prompt has a new hash, so these judgments never mix with 426's.
- Reasons are parsed leniently (any casing, fenced or indented quotes, a missing side allowed) into `JudgeReason(text, quote_a, quote_b, quote_a_found, quote_b_found)` and stored per call on the `DiffJudgment` as `first_reasons` and `second_reasons`. Reason text and each quote have a length bound, constants beside `JudgeReason`, as `LeakHit.excerpt` has. A reason over a bound is not stored and not shortened; the call's `reasons_dropped` count records it and the report prints the total.
- Each quoted line is looked up in that side's normalized diff, comparing with whitespace collapsed. A quote that is not found is stored as not found and shown so to the PM. The report prints the share of quotes found. This costs no call and catches an invented excerpt before the PM reads it.
- Rejected for over-size: forfeiting the larger diff (size is not quality), and a bounded view (a judge that sees part of a diff judges something else).
- Code facts: the harness-absent case list is `JudgePlan.harness_absent` (`diff_judge_plan.py`); `case_judgeable` and `Judgeability` are in `diff_pairs.py`. `combine`, `judge_pair` and the Bradley-Terry fit are in `replay/judge.py`, `replay/judging.py` and `replay/bradley_terry.py`.
- A pair's state, first match wins: a harness-absent side → skipped; a before/after pair whose replay is absent or has no `first_review_diff` → unknown; a config-absent side → forfeit; identical normalized diffs → unchanged; otherwise judged. Before-review results are their own contestant kind and are paired only with their own replay's final result.
- Bounds: reason text 1000 characters, each quote 4000.

### D9 — `sq benchmark grade` measures and never decides
Status: decided

- For each result and for the shipped code, the grader rebuilds the tree (start commit plus diff, tool config restored by section, as today), then restores every test file that existed at the start commit from that commit (`restore_test_files`), so a result cannot change the tests it is measured by. It runs the suite once and splits the counts: tests in files that existed at the start (`suite_passed`, `suite_failed`, `suite_errors`) and tests in files the result added (`producer_new_passed`, `producer_new_failed`, kept). It also records `lint_total`, `type_total` and the existing `test_edits`, `config_edits` and suppression counts.
- The shipped code is measured the same way, so the failures a slice causes by changing existing tests show on the `shipped` row as the baseline.
- The grading review and the snapshot stay, as the architecture's breakdown requires, and the report prints them (D11). `grade` keeps `--review-model` and `--max-cost`.
- Removed from `GradeResult` and the grade steps: every `hidden_*` and `injection_*` field, the `regression_*` fields, `run_hidden`, `run_regression`, the baseline node ids, and the `passed` property. `Exclusion.REFERENCE_FAILED` and the dropping of a case whose reference fails are deleted.
- A result with no grade prints "not measured" in the report. Grading is optional for the ranking: `judge` and `report` never require it.
- Code facts: `GradeResult` has no suite fields today; `suite_passed`, `suite_failed` and `suite_errors` are added. The suite run is split by whether each test's file path exists in the start commit's tree (`run.start.list_paths()`). The snapshot is taken before the test restore, as today, so it measures the result's own tree. `restore_tests` is unchanged: it restores each start test file the result modified or deleted, so every start test file runs as at the start commit. `GRADER_VERSION` becomes 3.
- Baseline node-id collection (`grade_services._collect_node_ids`, which runs the trace plugin) is removed. `inject_hidden` leaves `GradingAdapter` and `python_grading`. `GradingAdapter` gains `grader_commands(tree)`, which `grade_checks` uses instead of `case.grader_commands`. `benchmark.target_pass_rate_difference` is read only for the estimate and is removed with `grading_config.check_target_difference`.

### D10 — The PM checks a sample of the judge's reasons
Status: decided

- `sq benchmark judge-check BENCHMARK --count N --seed S` draws N pairs, seeded, from the pairs whose outcome is a pick: both orders chose the same result. Ties, `INCONSISTENT`, `INVALID`, forfeited and over-size pairs are not drawn. For each it shows the first call's pick and reasons, in that call's A and B labelling: each reason's sentence, then the lines it quoted from each side, with a mark on any quote not found in that side's diff (D8).
- For each reason the PM answers two keys: is it true (`y`/`n`), does it matter (`y`/`n`). Then one more: would the PM make the same pick (`y`/`n`). `s` skips the pair and `q` quits.
- The PM reads reasons and excerpts, not the diffs.
- Nothing shown names a writer, a config or the shipped code.
- Each checked pair is one `JudgeCheck` (benchmark, case, both refs, judge, the true and matters marks per reason, same pick, checked at). A rerun with the same seed skips pairs already checked.
- The report prints how often the PM agreed with the pick and what share of the reasons were true, each with n, and the share that mattered.

### D11 — The head-to-head report
Status: decided

- `sq benchmark report` on a benchmark whose cases are slice cases builds this report from replays, judgments, judge checks and grades. It does not go through `GradeMatrix`: no exclusion removes a case or a result. Public benchmarks keep their report.
- Comparability: the report uses only replays of the benchmark's case set version whose config identity (`ProducerConfigRef`: model, profile, effort sent, `tool_use`, `max_output_tokens`) is the same for every replay of that writer, whose review-loop reviewer is the benchmark's, and whose prompt identity is the same for every replay of a case; only grades of one grader identity; and only judgments of one judge model and one judge prompt hash. A record that differs is left out and counted in the footer as not comparable, with what differed. When the benchmark holds judgments of more than one judge, `report` and `judge-check` take `--judge-model` and refuse without it; with one judge they need no judge flag or config key.
- Before any dispatch on a benchmark that already holds replays, `run` compares their recorded squadron version and each config's `tool_use` and `max_output_tokens` with the current ones and refuses on a difference, naming it; the benchmark id hashes neither. What can only be known after a dispatch is caught by the comparability check above. A changed setup needs a new set name, which gives a new benchmark id.
- `run --retry-harness` (existing) deletes the benchmark's harness-absent replays and runs them again. A skipped pair has no record, so the next `judge` plans those pairs afresh.
- A case is ranked only when it is complete under every writer: every replay recorded and no pair pending. Forfeited, skipped, unchanged, unknown, over-size and `INVALID` pairs are not pending. A case that is not complete is left out of every table and counted in the footer.
- Ranking: one row per writer and one for `shipped`. A contestant's score on a case is its mean over its scored pairs there (win 1, tie or disagreement 0.5, loss 0; before/after, skipped, over-size and `INVALID` pairs are not in it). A contestant with no scored pair on a case has no score there, and that case is not in its mean. The row gives the mean over cases, the 95% interval from `bootstrap_mean_interval` over cases, the Bradley-Terry strength, and wins, ties, losses, forfeits. Rows are ordered by the mean. Two adjacent rows whose paired interval spans zero are marked "not distinguishable", by 426's paired statistic.
- Against shipped: per writer, wins, ties and losses against the shipped code and the win rate with n.
- Effect of review: per writer, over the before/after pairs: after better, tie, before better, unchanged (identical diffs), unknown (D6), and revisions run.
- Beside them, per writer and for `shipped`: cost per slice (mean and total, with the review share), turns and wall time (mean, with n), grading-review findings by severity and the snapshot's measures (means), suite failures and errors, new tests passed and failed, test edits, config edits and suppressions, lint and type totals (mean, with n measured), leak flags, absences by outcome with forfeits and skips counted apart.
- Footer: judge alias, pairs by state (judged, forfeit, skipped, unchanged, over size with the limit, invalid, pending), noise share, cases left out as incomplete, records not comparable, quotes found, and the PM's check (same pick, reasons true, reasons that matter).
- No composite score. The slice table and fix table of the old report are deleted.
- Code facts: no comparison of the recorded squadron version exists today; it is new. 426's paired statistic is `paired_stats.compare_pair` over per-case `d = 2·share − 1` with `pair_seed`, as `pairwise_report._pairs` computes it; the head-to-head report computes it itself, since `pairwise_report` is deleted. `h2h_report` may be split into `h2h_report_models.py`, `h2h_report.py` and `h2h_report_render.py` to keep files near 300 lines.

### D12 — One checkout per project, named by `--repo`
Status: decided

- `run`, `grade` and `judge` take `--repo` more than once. `report` and `judge-check` read stored records only and take none. `case_repos` maps each path's project id (`derive_project_id`) to the path. A case whose project no `--repo` matches is a refusal that names the project, before any dispatch; this is `judge`'s existing rule made common.
- The sandbox factory, the leak-rule source and the reference diff reader take the case's checkout from that map where they took one `repo_root`.
- The store and the benchmark settings (timeouts, samples, judge model) are read once, from the directory the command runs in. Today `run`, `grade` and `judge` pass the first `--repo` to `open_store` and to their service factories (`production_deps`, `grade_services`); they pass the command's directory instead, so the order of `--repo` changes nothing.
- Code facts: `derive_project_id` is in `metrology/identity.py`. `RepoOption` moves from `benchmark_fix_cases.py` to `cli/commands/benchmark_common.py` as a repeatable option. `make_sandbox_factory` is deleted (the build has no sandbox).

### D13 — `slice-cases sample` picks the first ranking's cases
Status: decided

- `sq benchmark slice-cases sample --from SET --set NAME --count N --seed S` writes a new set of N cases: projects in name order, taken round-robin, each project's cases in an order shuffled by the seed. With two or more projects in the source and N of two or more, the sample holds at least two. A larger N with the same seed keeps the smaller sample's cases and adds to them.
- Why a command: fifteen hand-picked `--case` flags would be a selection nobody can reproduce.

### D14 — An absence counts by its cause (PM ruling, 20261207)
Status: decided

- Conflicting file: `project-documents/user/architecture/420-arch.model-benchmark.md`, "Absent is not zero". The first version of this design charged every absent replay to its writer. The Project Manager ruled on 20261207: split by cause.
- An absence the writer caused (the replay's absence class is `config`: `producer_failed`, `no_commit`, `cost_cap`, `blocked`) forfeits that replay's pairs as a loss.
- An absence the harness caused (class `harness`: `environment_failed`, which a failed cf registration also ends as, `review_failed`, `no_run_state`, `frozen_text_mismatch`, `usage_limit`) skips that replay's pairs. No record is written for a skipped pair: `judge` and the report each derive it from the replay's absence class. No writer is charged or credited, and it is in no score. The case's other pairs are still judged.
- The existing table from outcome to absence class decides the cause; a leak verdict no longer sets it (D7).
- The architecture's "Absent is not zero" is amended to match: a harness absence drops the replay's pairs, not the whole case.

### Patterns and Conventions

- Every new enum value, record prefix, step name and flag is defined once and imported.
- Deletion is real: no flag, no dead branch, no compatibility shim for a removed stage. A helper that kept code still needs moves to a kept module (`is_test_side` out of `python_fairness`, `parse_source_ref` into `slice_case_build`, `latest_grader` out of `bench_report` into `grade_plan`, `RepoOption` and the sandbox factory out of `benchmark_fix_cases`, `HarnessFailure` and `harness_failure` out of `fairness` into `python_tree_files`).
- Helpers that move: `is_test_side` and `is_test_source` move with their private helpers to a new `benchmark/python_test_side.py`. `registry.fix_case_adapter_for` and `FixCaseAdapter` are deleted. `run_for_harness` is deleted with `fairness`.

## Implementation Details

### Migration Plan

Deleted modules (with their tests): `fairness`, `python_fairness`, `python_boundary`, `python_injection`, `test_first`, `test_sets`, `trace_verdict`, `pytest_trace/` (and its `pyproject.toml` path entry), `qualify`, `qualify_sandbox`, `qualify_stages`, `qualify_survivors`, `qualify_types`, `file_states`, `diff_classify`, `fix_discovery`, `fix_case_candidate`, `fix_case_runner`'s `FixCaseRunner`, `case_build`, `issue_freeze`, `yield_report`, `yield_measured`, `separability`, `slice_qualify`, `slice_qualify_run`, `slice_qualify_types`, `slice_yield`, `slice_discovery`'s merge and multiple-landing checks, `cli/commands/benchmark_fix_cases.py`; the old report chain: `bench_report`, `bench_report_render`, `report_tables`, `report_fix_table`, `report_slice_table`, `report_models`, `pairwise_report`, `pairwise_models`, `pairwise_render`; and from grading: `grade_estimate` (it estimates from `passed`) with everything only it used: `paired_stats.estimate_sample_count`, `PROJECTED_SAMPLE_COUNTS`, `MIN_SAMPLES_FOR_VARIANCE` and `z_total`, `SampleSizeEstimate`, `grade_store`'s `write_estimate`, `estimate_for` and `latest_estimate`, `grade_records`' estimate record, and the envelope's `sample_size_estimate` field and record type. From `benchmark_models`: `FixQualification`, `CandidateRejection`, `TestRejection`, `HiddenTestVerdict` and `fix_qualification_record_id`; `QualificationOutcome` stays for the public path. `python_failure` stays: it is the suite reporter's harness side. `python_tree_files` stays without its trace-plugin functions: `grader_commands_for` is how D2 resolves grader commands. `grade_matrix` stays with `RowKey`, `row_key_of` and `row_key_of_config`, which the public report reads; `GradeMatrix` and `Exclusion` are deleted. `report_rows` stays with what the public report imports (`mean_or_none`, `NO_VALUE` and the `fmt_*` helpers); its functions over `GradeMatrix`, `Cell`, `ReferenceLookup` and `ConfigIdentity` are deleted with the old report. `pair_row` stays.

Consumers updated in the same slice: `registry` (no fix-case adapter), `production_deps`, `slice_runner_wiring`, `slice_runner`, `slice_case_build`, `fix_case_runner`, `grade_services` (no baseline collection), `grade_one`, `grade_run`, `grade_result`, `grade_prepare`, `grade_checks`, `grade_plan`, `grade_runner`, `python_grading` and `python_suppressions` (the moved classifier), `python_tree_files`, `paired_stats`, `leak_rule_source`, `bench_refusals`, `bench_runner` and `benchmark_run_report` (no case drops), `replay_one`, `replay_deps`, `replay_outcome`, `replay_records`, `replay_review_loop`, `case_runners` (the protocol without `requalify`), `diff_pairs`, `diff_judge_runner`, `public_runner`, `public_import` (stops passing the five test-set fields), `public_grade_plan`, `report_public`, `report_rows`, `cli/commands/benchmark.py`, `benchmark_grade.py`, `benchmark_grade_public.py`, `benchmark_slice.py`, `pipeline/control_params`, and in `metrology`: `benchmark_store` and `slice_case_store` (the qualification and over-size-case methods go), `benchmark_replay_models` (`case_drops`), `benchmark_environment`, `models` (the envelope's `fix_qualification`, `slice_qualification` and `over_size_case` fields and their imports), `grade_store`, `grade_records`, `config/keys`; and `public_run_checks`, `cli/commands/benchmark_common.py` (D12), and `slice_task`, `grading_adapter` and `grading_config`. Config keys with no reader left are removed (`benchmark.qualification_repeats`).

Tests that pin removed behavior. Deleted with what they test: the tests of every deleted module, `test_grade_one_hidden`, `test_grade_one_regression`, `test_python_grading_inject`, `test_slice_requalify`, `test_bench_report_*`, `test_report_tables`, `test_mixed_kinds`, `test_fix_*`, `test_paired_stats_estimate`, and `test_public_runner`'s three requalification tests. Rewritten for the new behavior: `test_bench_runner_*`, `test_bench_interrupt`, `test_bench_refusals`, `test_benchmark_run_command`, `test_replay_one`, `test_diff_judge_*`, the remaining `test_grade_*`, `test_slice_case_*`, `test_slice_discovery`, `test_slice_runner`, `test_public_runner`'s reviewer tests (new signatures and home), `tests/cli/test_benchmark_report`, `tests/cli/test_benchmark_slice_build`, `test_slice_pipeline_end_to_end`, `test_slice_build_end_to_end`, `tests/cli/test_benchmark_grade`, `tests/cli/test_benchmark_judge`, `tests/metrology/test_benchmark_models`, `test_benchmark_replay_models` and `test_benchmark_store`. Support modules: `slice_qualify_support` is deleted; `grading_fixtures`, `grade_support`, `interrupt_support`, `pairwise_support`, `diff_judge_support`, `diff_judge_run_support`, `slice_case_support`, `slice_pipeline_support`, `slice_runner_support`, `public_support`, `public_grade_support` and `public_import_support` are updated where they build a removed field, record or method. `report_support` and `slice_pipeline_grading` import the deleted `bench_report` and are rewritten for the new report. `test_public_import`, `test_public_grade` and `test_public_wiring` change only where they name a removed field, method or record.

Test support moves: the helpers in `test_fix_case_runner.py` that kept tests import (`fix_case`, `CAPS`, `CONFIG`, `SQ_PATH`, `FakeSandbox`, `RecordingInvoker`) move to `tests/benchmark/runner_support.py`; `report_support.config()` moves to `tests/benchmark/bench_config_support.py`; `test_python_grading_clashes` is deleted with injection; `test_grade_runner_resume` loses its estimate cases; `tests/load/test_slice_runner_concurrency.py` is updated.

Docs and config: `commands/sq/benchmark.md`, `commands/agents/sq-benchmark/SKILL.md`, and `benchmark_run.py`'s message naming `fix-cases build` are updated. In `pyproject.toml` the pyright `executionEnvironments` entry for `pytest_trace` goes, and the `addopts` comment about tracing squadron's suite is corrected.

The system stays working because every command that survives is exercised by its own tests after each deletion group, and the public path's tests (`test_public_*`, `test_report_public`) must pass with only the changes listed above.

### API Contracts

```
sq benchmark slice-cases build --set NAME --repo PATH [--repo PATH ...]
sq benchmark slice-cases sample --from SET --set NAME --count N --seed S
sq benchmark run --set NAME --model ALIAS ... --max-cost USD [--max-cost-per-replay USD] [--retry-harness] --repo PATH ...
sq benchmark grade BENCHMARK --max-cost USD [--review-model ALIAS] --repo PATH ...
sq benchmark judge BENCHMARK --max-cost USD [--judge-model ALIAS] [--judge-cost USD] --repo PATH ...
sq benchmark judge-check BENCHMARK --count N --seed S [--judge-model ALIAS]
sq benchmark report BENCHMARK [--json] [--judge-model ALIAS]
sq benchmark prune-legacy [--yes]
sq run PIPELINE ... --until STEP
```

Build output, one line per slice, then counts:

```
squadron  slice 437  case case-…  (fork 1a2b3c4d5e6f, 14 code paths)
squadron  slice 431  no_design_at_fork: no 431-slice.*.md at 9f8e7d6c5b4a
amoeba    slice 112  no_landing
cases 171 · no_design_at_fork 9 · no_tasks_at_fork 6 · no_code_change 4 · no_landing 12
case set all v1
```

### Database / Storage Schema

- `BenchmarkCase`: `case_id`, `project_id`, `kind`, `start_sha`, `reference_sha`, `task_text`, `provenance`.
- `ImplementationReplay`: adds `first_review_commit_sha`, `first_review_diff`.
- `OverSizePair`: `oversizepair-<benchmark 12>-<case 12>-<hash of sorted refs, prompt hash, alias, 12>`.
- `DiffJudgment`: adds `first_reasons` and `second_reasons`, tuples of `JudgeReason` (`text`, `quote_a`, `quote_b`, `quote_a_found`, `quote_b_found`), empty by default, and `first_reasons_dropped` and `second_reasons_dropped`, 0 by default.
- `JudgeCheck`: `judgecheck-<benchmark 12>-<case 12>-<hash of sorted refs, prompt hash, alias, 12>`; one per pair and judge, a second check replaces the first.
- `GradeResult`: D9.
- All are optional sibling payloads in the envelope, keyed as their neighbours are.

## Integration Points

### Provides to Other Slices

- `sq run --until`, usable by any pipeline.
- A multi-project slice-case set and the head-to-head records, which a later slice (writers that are not Claude models) adds configs to without new code.

### Consumes from Other Slices

- 424's caps and bound: a run still refuses without both caps and prints its bound first; a replay's cap now covers the writer, its reviews and its revisions.
- 426's judge loop, budget and resume; 429's arm plumbing.
- A project that is not Python fails environment resolution in every writer's replay: harness absences, so the case's pairs are skipped and no row is scored on it (D14).

## Success Criteria

### Functional Requirements

- [x] `slice-cases build` with two `--repo` paths writes one set holding cases of both projects, with no model call, no sandbox and no suite run.
- [x] Run on squadron, amoeba, trading-data and migratory, it writes the cases whose fork has guide templates (74 on 2026-12-09; forks without them are rejected as `no_guide_at_fork`).
- [x] `sq run P6 <slice> --until revise-code` runs through the revise loop and stops before DEVLOG, merge and summary.
- [x] A slice replay record holds the final diff, the first-review diff and the review loop summary.
- [x] A replay whose leak scan flagged something is judged and ranked, and the report prints the flag.
- [x] `judge` compares every writer with every other and with the shipped code, in both orders, and each writer before review with itself after; one absent replay does not stop the rest of its case.
- [x] `judge` refuses a judge whose model is a writer's.
- [x] Each judge call stores its pick and up to five reasons with the lines quoted from each side.
- [x] `judge-check` shows a sampled pair's reasons and excerpts with no writer named, records the PM's marks, and the report prints how often the PM agreed with the pick and what share of the reasons were true.
- [x] `report` prints the ranking with intervals, win rates against shipped, the effect of review, cost per slice, counts and leak flags.
- [x] `prune-legacy` lists, and with `--yes` removes, every record of D3; afterwards a store scan logs no unreadable-record warning.
- [x] A first ranking (a pilot) exists in which 5 slices are ranked (complete, with at least one scored pair for every row) with sonnet and opus, one sample each, and its report is saved under `user/reference/`. If fewer are ranked, the set is redrawn with a larger `--count` under a new name and the same seed, and run.
  - Outcome (PM accepted 2026-12-09): the pilot ran and its report is saved (`user/reference/head-to-head/20261209-pilot-ranking.md`), but ranked 0 of 5 cases; the ranked first run is left to a later run.

### Technical Requirements

- [x] No module, test, flag or config key of the deleted stages remains; a grep for `requalify`, `fairness` and `CaseDrop` in `src/` finds nothing, and `hidden_tests` is found only in the case identity's key list (D2).
- [x] Stored public cases, sets, replays and grades load unchanged, checked against a public case JSON written by 0.25.2.
- [x] `ruff format`, `ruff check`, `pyright` with zero errors, and the benchmark, pipeline and CLI tests pass.
- [x] No test makes a model call; the judge, the writer and the human's keypresses are injected.

### Integration Requirements

- [x] `sq benchmark run`, `grade-public` and `report` on a public set behave as in 0.25.2, on the existing fixture, except that no case is re-qualified or dropped before its replay (D7).
- [x] `--producer-only` runs are unchanged by `--until`.

### Verification Walkthrough

Verified 2026-12-09 (steps 1–4 and 8 re-run in the completion step; steps 5–7 by the pilot, Task 36). Paths assume the PM's checkouts under `~/source/repos/manta/` (`squadron`, `amoeba`, `trading-data`, `migratory`).

1. Remove what no longer loads:
   ```
   sq benchmark prune-legacy          # counts per record type, deletes nothing
   sq benchmark prune-legacy --yes
   ```
   Expect counts and no deletion without `--yes`. Copy the store directory (`sq config get metrology.store_dir`) aside first. After the pilot's prune this prints `0 record(s) to remove.` A store scan may still log `Skipping unreadable metrology record` for old `snapshot-*.json` code snapshots; they are not benchmark records and are left alone.
2. Build the cases from four projects and look at the counts:
   ```
   R=~/source/repos/manta
   sq benchmark slice-cases build --set all \
     --repo $R/squadron --repo $R/amoeba --repo $R/trading-data --repo $R/migratory
   ```
   Expect a line per slice rejected, then `cases 74 · no_design_at_fork 26 · no_tasks_at_fork 6 · no_guide_at_fork 80 · no_landing 179 · not_landed 2 · landed_elsewhere 8 · reflog_unavailable 23 · fork_not_ancestor 3` (counts on 2026-12-09; they move as the projects add slices) and `case set <name> v1` (a new name; a name that exists gets the next version). It finishes in seconds and prints no cost. Only slices whose fork has the guide as tracked files are cases (`no_guide_at_fork`: a sandbox never fetches the guide submodule).
3. Draw cases:
   ```
   sq benchmark slice-cases sample --from all --set pilot5 --count 5 --seed 1
   ```
   Expect a per-project count (with `--count 15`: five each from squadron, amoeba and trading-data) and `case set <name> v1`, spread over at least two projects.
4. Try `--until` on a real slice in a scratch checkout:
   ```
   sq run P6 <slice> --until revise-code --dry-run
   ```
   Expect `run_until: revise-code` in the params and the steps `branch-0`, `implement-1`, `close-out`, `revise-code` (loop: `revise`, `review-1`) and nothing after.
5. Replay. The bound is printed before the first dispatch:
   ```
   sq benchmark run --set pilot5 --model sonnet --model opus --samples 1 \
     --max-cost-per-replay 20 --max-cost 200 --repo … --repo … --repo … --repo …
   ```
   It can be stopped and rerun; recorded replays are skipped (after a usage-limit stop, rerun after the reset time with `--retry-harness`). Note the benchmark id it prints. A replay takes 12 to 55 minutes, so run it in a session with no command time limit.
6. Measure, judge, and judge a sample by hand:
   ```
   sq benchmark grade <id> --review-model sol-r --review-cost <USD> --max-cost <USD> --repo … --repo …
   sq benchmark judge <id> --judge-model sol-r --judge-cost 0.50 --max-cost 30 --repo … --repo …
   sq benchmark judge-check <id> --count 20 --seed 1
   ```
   `judge --judge-model sonnet` refuses, naming sonnet as a writer. `judge-check` shows, for each sampled pair, the judge's pick and its reasons with the quoted lines from A and B, and asks per reason "true?" and "matters?", then "same pick?". No writer is named. A pair takes minutes. `grade` needs `--review-cost` for a reviewer with no stored grade.
7. Read the result:
   ```
   sq benchmark report <id>
   ```
   Expect D11's sections: ranked rows with intervals, the noise share, and the PM agreement line (no checks until `judge-check` is run). The pilot (`bench-fe61c88717e8c9c1`, saved in `user/reference/head-to-head/20261209-pilot-ranking.md`) ranked 0 of 5 cases: see the caveat below.
8. Confirm the public set still reports: `sq benchmark report <public benchmark id>` prints the same text as the target's build run from a temporary worktree (`git worktree add <tmp> <target>`, `uv run sq benchmark report <id>`, `git worktree remove <tmp>`).

Caveat: steps 5–7 ran in the pilot. Its replays ended 5 committed, 3 blocked on resources a sandbox lacks (a test database) and 2 at the $20 cap, and no case was ranked: the runner registered each sandbox under a random directory name, so the two replays of a case had different prompt hashes. That is fixed (`_project_name`, with a test), but the pilot's records cannot be ranked. The Project Manager accepted the pilot as it stands; a ranked run is left to the next run.

### Test Cases

- Slice landed twice → the case uses the first landing.
- Slice whose branch merged the target, design and task file on the target before the merge → a case; its reference diff holds only the branch's paths.
- Slice whose design was written on its branch, which then merged the target → `no_design_at_fork`, no case.
- Design at fork but no task file → `no_tasks_at_fork`, no case.
- `--repo` given twice for one project → refused, naming the project.
- Rebuild of an unchanged repo → same case ids, set version unchanged.
- Stored public case JSON with the five empty fields → loads, id unchanged.
- Stored 426 slice case with a non-empty `superseded_tests` → fails validation, listed by `prune-legacy`.
- `--until` naming a step inside a loop, or an unknown step → refused before the run starts.
- Resume of an `--until` run → still stops at the step.
- Review passes first time → no revision, the before/after pair makes no call and no record, report counts it "unchanged".
- Revise loop runs out of rounds → outcome `committed`, last verdict recorded, pause not answered.
- Writer stops with a question mid-implement (checkpoint kind `agent_question`), or leaves a BLOCKED task (`awaits_human`) → standing answer, `pauses_answered` 1.
- Implement step made no commit → first-review fields `None`, WARNING, no before/after pair, report "unknown", case not pending.
- One writer's replay ended `cost_cap` → its pairs are forfeits, a loss for it; the other writers' pairs in that case are judged.
- One writer's replay ended `environment_failed` or `review_failed` → its pairs are skipped, in no writer's score; the case's other pairs are judged.
- Every writer's replay of a case ended `environment_failed` (no plan at the fork, or not a Python project) → no pair is scored and the case is in no row's mean, `shipped` included.
- One call of a pair has no parsable pick → `INVALID`, in no score and not in the noise share, counted in the footer.
- A win in one order and a tie in the other → `TIE`, not counted as noise.
- A recipe review inside a replay → `review_loop` holds the recipe's name and joined models, and no `RecipeReview` record reaches the user's store.
- `-p run_until=…` → refused as a reserved key.
- `run` resumed after the alias's `max_output_tokens` or the squadron version changed → refused before any dispatch, naming the difference.
- `run --retry-harness` after an `environment_failed` replay → that replay runs again, and the next `judge` judges its pairs.
- First `judge` of a judge with no stored judgment and no `--judge-cost` → refused, naming the flag.
- `run` with no `--max-cost-per-replay` and no config cap → refused, naming the flag and the key.
- A git call fails in the second repo of a build → error, no set version written.
- `prune-legacy --yes` killed after the cases are deleted, or after the sets are deleted and before the runs, then rerun → removes every remaining dependent record.
- Point read of a legacy case before `prune-legacy` → the store's error.
- A replay whose config identity differs from its writer's others, or whose prompt identity differs within its case, or a grade under another grader identity → left out of the report and counted as not comparable.
- A case with one writer not yet replayed → left out of every table and counted as incomplete.
- Judgments of two judges and no `--judge-model` → `report` refuses, naming both.
- A result that edits an existing test file → the file is restored before the suite runs and the edit is counted in `test_edits`.
- A result that adds a test file → its tests are counted in `producer_new_passed` and `producer_new_failed`, not in the suite counts.
- `judge-check` key that is not offered → asked again, nothing recorded.
- `judge-check` input closed or interrupted during a pair → that pair is not recorded, earlier pairs are kept, exit non-zero with a message.
- `judge-check` with no terminal on stdin → refused before any pair is shown.
- One pair over the limit → `OverSizePair`, other pairs judged; limit raised and `judge` rerun → that pair judged, no longer counted over size.
- The two orders disagree → 0.5 each, counted in the noise share.
- Judge alias resolves to a writer's model under another alias → refused.
- Judge reply with six reasons → the first five are stored.
- Judge reply with a pick and no reasons → a valid judgment with zero reasons, counted in the report.
- Reason with a quote for one side only → stored with the other side empty.
- Quote that differs from the diff only in whitespace → found; a quote not in that side's diff → stored as not found and marked for the PM.
- Reasons in the real reply format of the configured judge model (a recorded reply as the fixture) → parsed.
- `judge-check` quit after 5 of 20, rerun with the same seed → continues at the sixth.
- `judge-check` on a sampled pair whose first call has no reasons → asks only "same pick?".
- `judge-check` with fewer judged pairs than `--count` → takes all of them and says how many.
- Leak verdict `leaked` on a slice replay → ranked, flag printed; on a public replay → not graded, as before.
- No grades stored → report prints "not measured" and the ranking is complete.
- Suite cannot be collected in a result's tree → counted as errors with the reason.
- Case whose project has no `--repo` → `run` refuses before any dispatch, naming the project.
- `prune-legacy` with nothing to remove → prints zero counts, exit 0.
- `run --repo A --repo B`, then `judge --repo B --repo A` from the same directory, with `metrology.store_dir` differing between A and B → both use the directory's store and settings.
- Replay pauses on a usage limit → outcome `usage_limit`, harness absence, the run stops and prints the reset time; no writer forfeits.
- Replay start in a detached sandbox → the runner creates the base branch, `branch: enter` creates the slice branch from it and finds a clean tree.
- `P6`'s `review-model` default changed after replays were recorded → `run` refuses, naming both reviewers.
- Two writers' replays of a case both ended `cost_cap` → their pair is a `TIE` forfeit; one `cost_cap` and one `environment_failed` → skipped.
- `judge-check` sample → holds no tie and no `INCONSISTENT` pair.
- Judge reply with a quote over its bound → that reason is not stored, `reasons_dropped` is 1, the pick is kept.
- Build with two repos on different targets → each repo's slices are read at its own target.
- `--until` with `--producer-only` → refused before anything runs.

## Risk Assessment

### Technical Risks

- The result rests on a judge. A judge that favours length or one writer's style gives a confident wrong ranking.
- Deleting about thirty modules that kept code imports from can break the public path.
- A slice-sized `P6` run with review costs dollars and tens of minutes; the first ranking is 10 of them, one after another.

### Mitigation Strategies

- The PM.s check of the judge.s reasons, the share of quotes found and the noise share are printed with every ranking, and the judge is never a writer.
- Deletion goes in groups, each ending with the full benchmark and CLI tests and the public fixture test.
- The run prints its bound first, stops at its caps and resumes; the first ranking is the last task and needs nothing after it but `judge` and `report`.

## Implementation Notes

### Development Approach

Order, each group ending green. It differs from the first draft's order because the grade path uses the trace plugin and hidden injection until D9 lands, and the slice path uses `slice_qualify*` until D1 and D5 land:

1. `--until` (D5).
2. `case_repos` and the store from the command's directory (D12).
3. Grader commands from the tree (D2, D9).
4. The git-only build and `sample` (D1, D13).
5. Reviewer helpers, re-qualification and case-drop removal, pauses by checkpoint kind, the review-loop arm, first-review diff, leak flag, changed-setup refusal (D5, D6, D7, D11).
6. Old report removal, then the estimate and reference drop, then grade reduced to counts (D9). Between the old report's removal and the head-to-head report, `sq benchmark report` on a slice benchmark refuses with a named error.
7. Deletion of the fix kind and the qualification stack, then the `BenchmarkCase` fields (D2, D4, D7).
8. Judge, `judge-check`, report (D8, D10, D11).
9. `prune-legacy` (D3).
10. The first ranking: sample, run, grade, judge, report. The implementer starts the run with its caps and bound and leaves the PM's `judge-check` sample for the PM.

Tests use fixture repositories and injected dispatchers throughout; only step 8 calls a model.

### Special Considerations

- `prune-legacy` deletes files in the user-level store. It lists before it deletes, and it touches only record files whose envelope it has read.
- The first ranking's replays take many hours end to end; the run is resumable and should be started in the background.
- The four projects must be Python for their replays to run; a non-Python project's cases are harness absences for every writer, so their pairs are skipped and no row is scored on them (D14).
