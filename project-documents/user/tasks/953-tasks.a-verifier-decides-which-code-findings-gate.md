---
docType: tasks
slice: a-verifier-decides-which-code-findings-gate
project: squadron
lld: user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md
dependencies:
- 434-recipe-reviews-in-pipelines
- 435-repeated-reviewers-and-finding-dedupe
- 437-line-pass-pair-as-the-code-gate
projectState: 0.25.12 released; slice 953 design complete (review CONCERNS, responses
  committed); no 953 code exists
dateCreated: 20261214
dateUpdated: 20261214
status: complete
turns: 53
promptTokens: 3880413
cachedTokens: 3553717
cacheWriteTokens: 326660
completionTokens: 54709
durationSeconds: 574.8
costUsd: 4.418702
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-5:
    rounds: 1
    costUsd: 4.4187016
    completionTokens: 54709
---

# Tasks: A Verifier Decides Which Code Findings Gate

## Context Summary
- A recipe can list `verifiers`. After the dedupe stage, each reviewer run's gating CONCERN findings that only that run raised go to the first verifier, which answers KEEP or DROP. Each later verifier is asked only about what all earlier ones answered DROP. A finding every verifier answers DROP is *disputed*: it leaves the verdict and the reviser's findings, and is listed in the review file with each verifier's reason.
- It ships as the opt-in recipe `haiku-line-pass-verified`. No pipeline default changes.
- All decisions are in the slice design (the `lld` above). A task that implements a decision cites it (D1–D9); read that part first. The design governs where this file is brief.
- The model for the new stage is the dedupe stage of slice 435: `recipes/dedupe_stage.py`, the dedupe branches in `stage_config.py`, `recipe_merge.py` and `recipe_record.py`, and their tests.
- Order: pure rules, shared code moved, the readers of a verify stage (review file, real-work report), then the recipe key with everything that runs it, the shipped recipe, docs, and last the measurement of D8. The key comes after its readers so that no commit accepts `verifiers` and ignores it.
- Out of scope (design § Technical Scope): pipeline defaults, document reviews, the `comb` template, `verifiers` with `combs`, the JSON output, pre-existing findings (slice 954), counting disputed findings on real runs (slice 955).
- Next: Phase 6 on branch `953-slice.a-verifier-decides-which-code-findings-gate`, forked from the target (`cf config get git.integration_branch`, or `main` if empty).

### Rules for every task
- Use `.venv/bin/` tools. Before each commit of code: `ruff format`, `ruff check`, `pyright` (zero errors project-wide), and the tests for the touched area.
- **Existing tests.** Mechanical updates (a moved or renamed name, a changed signature, a pinned set, count or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins; note each such test under the task. Tests named below are examples, not the whole list.
- Tests make no model call. Use `tests/recipes/support.py` (`run_scripted`, `ScriptedReviewCall`, `decisions_text`, `stage`) and extend its helpers instead of writing new ones.
- The test environment has no provider keys (`tests/conftest.py` removes them). A test that goes through `validate_recipe_review` with an OpenRouter verifier sets `OPENROUTER_API_KEY` with `monkeypatch.setenv`.
- Source paths below are relative to `src/squadron/`, test paths to the repository root.

---

## Part A — Rules and shared code

## Task 1: `StageKind.VERIFY` and the two pure rules (D1, D2, D3) — Effort 1
- [x] `metrology/recall_run_models.py`: add `StageKind.VERIFY = "verify"` with a one-line comment, as `DEDUPE` has. Update the comments that describe a stage's `findings` and `decisions` in `metrology/recipe_review_models.py` to cover a verify stage.
- [x] `recipes/kept_findings.py`: add `verifiable(findings, grouped_ids)`. It returns, in order, the findings with severity CONCERN whose id is not in `grouped_ids` (the ids of this reviewer run's findings that are in an OK dedupe group). Compare with `Severity.CONCERN.value`.
- [x] `recipes/kept_findings.py`: add `apply_verifier(findings, decisions)`. It returns, in order, the findings whose decision is DROP. KEEP, UNDECIDED and a missing decision are not returned.
- [x] Success: both functions are pure, and nothing calls them yet

## Task 2: Tests for the pure rules — Effort 1
- [x] `tests/recipes/test_kept_findings.py`:
  - [x] `verifiable`: a CONCERN in no group is returned; a FAIL, a NOTE, a PASS and a grouped CONCERN are not; no groups returns every CONCERN, in order
  - [x] `apply_verifier`: KEEP, DROP, UNDECIDED and a missing decision in one input; only the DROP finding is returned
- [x] Success: tests pass

**Commit**: `feat: add the rules for which findings a verifier is sent and disputes`

## Task 3: Pin `haiku-line-pass` as it ships — Effort 1
- [x] `tests/recipes/test_identity_pins.py` pins `haiku-line-pass` without its `dedupe`. Add a test that pins the shipped recipe whole. These values were computed on 20261214 from the code before this slice; do not regenerate them.
  - [x] `recipe_hash`: `a387f114dc01c78c4fd3bab78c478e15b608cac639acbd5963fe7a1c641084d5`
  - [x] Stage config keys with `REVIEW_TEMPLATE_HASH`: the two already in `PINS["haiku-line-pass"]`, then `caba177ad0a158c36740e19aeba9d25dcc4319f098504cec1abb06ba5f850ff2` for the dedupe stage
- [x] `tests/recipes/test_recipe_merge.py`: run the shipped `haiku-line-pass` with scripted answers that give a merged finding, a finding raised once and a not-gating finding. Assert that the whole `stage_section` equals the text the code renders now, stored in the test.
- [x] Success: both tests pass before any change under `src/`
- Verified: both pass against `main`'s `src/` as well (Tasks 1-2 had already added the stage kind and pure rules).

**Commit**: `test: pin the identity and Recipe section of the shipped haiku-line-pass`

## Task 4: Move the code the verify stage shares (D3) — Effort 2
Behavior does not change in this task.
- [x] `recipes/stage_run.py`: add `run_decision_stage(run, required, findings)`, moved from `recipe_runner._run_comb` with `_warn_counts`. It records the stage and returns the decisions by finding id, or `None` when the stage failed.
  - [x] With no findings it records an OK stage, makes no call and returns an empty dict
  - [x] The "no parseable decision line" reason starts "the comb's output" for a comb stage, as today, and "the verifier's output" for a verify stage
  - [x] Keep the logger name `stage_run.py` already uses (`squadron.recipes.recipe_runner`)
- [x] `recipes/recipe_runner.py`: `_run_comb` calls it, then returns `pass_through(findings)` for `None` and `apply_comb(findings, decisions)` otherwise
- [x] Move `_ok_runs` from `dedupe_stage.py` to `stage_run.py` as `ok_runs`; `dedupe_stage.py` imports it. Rename the local variable `ok_runs` in `run_dedupe_stage`, which would otherwise shadow the import and raise `UnboundLocalError`.
- [x] Move `recipe_merge._dedupe_groups` to `recipe_outcome.py` as `ok_dedupe_groups(stages)`, taking the stages instead of the outcome; `recipe_merge.py` imports it
- [x] Success: `tests/recipes`, `tests/pipeline/actions/test_review_recipe.py` and `tests/cli/test_review_recipe.py` pass with no assertion changed. They cover the moved code, so this task has no test task of its own. The verifier's wording of the reason is first reached in Task 15.

**Commit**: `refactor: share the comb stage body, the OK runs and the dedupe groups`

---

## Part B — Readers of a verify stage

## Task 5: The review file shows verify stages and disputed findings (D7) — Effort 2
- [x] `recipes/recipe_outcome.py`: add a frozen dataclass `DisputedFinding` (`finding: RecallFinding`, `reasons`: one `(verifier alias, reason or None)` pair per verifier, in order) and `ReviewerOutcome.disputed: tuple[DisputedFinding, ...] = ()`. Nothing sets it until Task 14.
- [x] `recipes/recipe_merge.py`, `_counts`: add a VERIFY branch before the comb's wording
  - [x] OK stage: `confirmed N / disputed M / undecided K`, counted from KEEP, DROP and UNDECIDED. Define the words "confirmed" and "disputed" once, as constants beside this code.
  - [x] Failed stage: `N not verified`, where N is the number of findings it was sent
- [x] "Disputed" table: after the category table, one row per disputed finding, with the columns of the category table and then `Disputed by`
  - [x] The last cell is `<alias>: <reason>` per verifier, joined by `; `. A verifier that gave no reason shows `_NO_VALUE` as its reason.
  - [x] Every cell goes through `_cell`
  - [x] Both tables render through one helper. `NOT_GATING_HEADING` is written once when either table has a row. With only disputed findings, the heading is followed by the "Disputed" table alone.
- [x] `not_gating_count` counts both kinds. Update the comments that say the count is the category filter's alone: `RecipeReviewInfo.not_gating` in `review/models.py`, and `NO_GATING_FINDINGS_LINE` in `review/persistence.py`.
- [x] Update the module docstring of `recipe_merge.py`
- [x] Success: Task 3's pin of the rendered Recipe section passes unchanged

## Task 6: Tests for the review file — Effort 2
- [x] `tests/recipes/support.py`: let `stage` take `decisions`. Build `RecipeOutcome` values directly, since no recipe can run a verify stage yet.
- [x] `tests/recipes/test_recipe_merge.py`:
  - [x] A verify row: the label `verify rev-a > v1 > v2`, and its confirmed, disputed and undecided counts
  - [x] A failed verify stage: the row reads `N not verified`, the "Failed stage" line names it, and the review is still complete
  - [x] A disputed finding has one row with both verifiers' reasons; a verifier with no reason shows the placeholder
  - [x] Category rows and disputed rows together: one heading, two tables, and `not_gating` equals the rows of both
  - [x] Every gating finding disputed: verdict PASS, no findings, and `format_review_markdown` writes the "No gating findings" line
  - [x] A title and a reason that each contain `|` and `- [CONCERN] `: one table row, and the review parser finds no finding in the saved text
  - [x] A recipe with no verifier and a not-gating finding: no "Disputed" table
  - [x] `to_dict()` keys of a result with a verify stage equal a single-model result's, as `test_to_dict_keys_match_a_single_model_result` checks
- [x] Success: tests pass

**Commit**: `feat: show verify stages and disputed findings in a recipe's review file`

## Task 7: The real-work report flags verify stages (D9) — Effort 1
- [x] `benchmark/recall/real_work.py`: add the flag constant with the text `disputed counted as kept`, beside `EFFORT_DIFFERS`. `build_rows` appends it to a row when any of its records holds a verify stage. `chain_counts` does not change.
- [x] `tests/benchmark/recall/test_real_work.py`:
  - [x] A row with one record that holds a verify stage has the flag, in `flags` and in the rendered row; a row with none does not
  - [x] `chain_counts` of a record with a verify stage counts the disputed finding as kept
- [x] `tests/recipes/test_recipe_record.py`: a record with a verify stage round-trips with its kind, findings and decisions, and the schema version stays 1
- [x] Success: tests pass

**Commit**: `feat: flag real-work rows whose disputed findings count as kept`

---

## Part C — The `verifiers` key

Tasks 8 to 15 share one commit: a build that loads `verifiers` must also plan, check and run it.

## Task 8: The recipe key (D1, D4) — Effort 2
- [x] `recipes/recipe.py`: add `verifiers: tuple[str, ...] | None = None`, include it in `__hash__`, and add its aliases last in `member_aliases`
- [x] Refuse at load, beside the other checks: an empty list ("verifiers is empty; omit it for no verifier"), a repeated alias, and `verifiers` with `combs`
- [x] `required_stages`: after the dedupe stage, for each reviewer and each repeat, one `RequiredStage(VERIFY, reviewer, verifiers[:depth], repeat)` per depth, in order
- [x] `recipes/recipe_record.py`, `recipe_hash`: add `verifiers`, in listed order, only when it is set. Update the comment above.
- [x] Update the docstrings of both modules
  - Close-out audit: the `recipes/recipe_record.py` module docstring had not been updated; added then.
- [x] Success: Task 3's pins pass unchanged

## Task 9: Tests for the recipe key — Effort 1
- [x] `tests/recipes/test_recipe_options.py`:
  - [x] `verifiers: []` is refused and the message says to omit it; a repeated alias is refused; `verifiers` with `combs` is refused
  - [x] Two recipes that differ only in `verifiers` are not equal and have different `recipe_hash` values; a different order gives a different hash
  - [x] `required_stages` of a two-reviewer recipe with `dedupe` and two verifiers: reviews, dedupe, then four verify stages in reviewer order
  - [x] A recipe with `repeat: 2` has verify stages for each repeat
- [x] Success: tests pass

## Task 10: Stage identity (D4) — Effort 1
- [x] `recipes/stage_config.py`, `stage_alias`: a VERIFY stage's alias is the last of its chain, as a COMB stage's is
- [x] `recipes/stage_config.py`, `planned_stages`: a VERIFY stage's config is `alias_stage_config(verifier, comb_hash)`
- [x] Update the module docstring
- [x] Success: no other branch on the stage kind in `src/` treats a verify stage as a review. Read the uses `grep -rn "StageKind\." src` lists; the ones under `benchmark/recall/` other than `real_work.py` never see a verify stage, because Task 12 refuses the recipe.

## Task 11: Tests for stage identity — Effort 1
- [x] `tests/recipes/test_stage_config.py`: each verify stage's config equals `alias_stage_config(verifier, builtin_template_hash(COMB_TEMPLATE_NAME))`; `stage_alias` gives the verifier; `plan_recipe` has every verifier in `models`
- [x] Success: tests pass

## Task 12: Refusals (D5, D9) — Effort 2
- [x] `recipes/model_ref.py`, `check_recipe_members`: check verifier aliases under the role "verifier"
- [x] `recipes/model_ref.py`, `validate_recipe_review`: refuse each of these with a `ReviewModelError` that names the recipe and the verifier, in this order:
  - [x] A review with no diff, in the comb refusal's words with "verifier" for "comb"
  - [x] A verifier whose alias has `tool_use` false (`model_allows_tools`)
  - [x] A verifier whose profile names a key variable (`api_key_env`) that is unset or empty in the environment. The message names the variable. Read the profile with `providers.profiles.get_profile` and that one variable only; do not call the auth strategy.
  - [x] A verifier whose alias has no profile, or names a profile that does not exist. `get_profile` raises `KeyError` for the second; the callers catch only `ReviewModelError`.
- [x] `benchmark/recall/recipe_dirs.py`: `load_benchmark_recipes` refuses a recipe with `verifiers`, in the existing refusal's message with `verifiers` as the key. `_refused_key` checks `verifiers` first: today it returns `None` for any recipe with no `repeat: 2`, and would name `dedupe` for one that has both. Update the comment and the docstring.
- [x] Success: the review refusals live in `model_ref.py` only, so `sq review`, the pre-run check and the review action all get them; the case-set refusal lives in `recipe_dirs.py`

## Task 13: Tests for the refusals — Effort 2
- [x] `tests/recipes/test_model_ref.py`:
  - [x] An unknown verifier alias is refused naming it, also when no template is given
  - [x] `verifiers` with no diff is refused
  - [x] A verifier with `tool_use` false is refused naming the alias
  - [x] The profile's own key variable unset while `OPENAI_API_KEY` is set: refused, naming the alias and the variable; the same with the variable set to an empty string
  - [x] The key set: passes. A verifier on a profile with no key variable (`sdk`): passes with no key set.
  - [x] A verifier on a profile that does not exist is a `ReviewModelError`
- [x] `tests/pipeline/test_classification.py`: the pre-run check refuses a project recipe whose verifier's key is unset, and passes it with the key set
- [x] `tests/benchmark/recall/test_repeat_dedupe_refusal.py`: the `run`, `label` and `report --set` commands refuse a recipe with `verifiers` and `dedupe` and no `repeat`, naming `verifiers`
- [x] Success: tests pass

## Task 14: The verify stage and the runner (D2, D3, D5) — Effort 3
- [x] Create `recipes/verify_stage.py` with `run_verify_stages(run, verifiers, outcomes)`. It returns the reviewer outcomes in the same order, with disputed findings moved from `kept` to `disputed`.
  - [x] Go through the outcomes one after another. An outcome not in `ok_runs` is returned unchanged and gets no verify stage, as a failed reviewer gets no comb stage.
  - [x] The grouped ids are the members of `ok_dedupe_groups(run.progress.stages)` that belong to this reviewer run (`dedupe.run_key`)
  - [x] The first verifier is sent `verifiable(outcome.kept, grouped_ids)`. Each later one is sent what `apply_verifier` returned for the one before. A failed stage passes on nothing.
  - [x] Every verifier in the list gets a stage, also when there is nothing to send it: that stage is OK with no call
  - [x] What the last verifier returns is disputed. Collect each verifier's reason for it from the decisions of each stage.
- [x] `recipes/recipe_runner.py`: `run_recipe` calls it after the dedupe stage when the recipe has `verifiers`. Update the module docstring.
- [x] Success: the stages run in the order `required_stages` lists them, and any exception other than `ProviderError` propagates as it does from a comb

## Task 15: Tests for the verify stage — Effort 3
- [x] Create `tests/recipes/test_verify_stage.py` with a two-reviewer, two-verifier recipe run through `run_scripted`
- [x] What is sent:
  - [x] Only gating CONCERN findings are sent: not a FAIL, a NOTE or a finding the category filter left out. The call uses the `comb` template.
  - [x] A CONCERN finding in an OK dedupe group is not sent
  - [x] With no `dedupe` key, with a failed dedupe, and with a dedupe that made no call, every gating CONCERN is sent (parametrized)
  - [x] A reviewer run with nothing to verify has OK verify stages with no call and no cost
  - [x] One reviewer run failed: the other run's findings are still verified, and the failed run has no verify stage
- [x] The rule:
  - [x] First verifier KEEP: the finding gates, and the second verifier's stage makes no call
  - [x] DROP then KEEP: the finding gates. DROP then DROP: it is disputed, with both reasons in order
  - [x] An answer that leaves a finding out: UNDECIDED, the finding gates, and the stage's row counts it as undecided
  - [x] With one verifier in the list, its DROP is enough
- [x] Failures, each with `outcome.complete` true and a WARNING in the log:
  - [x] First verifier raises `ProviderError`: every finding gates, the second verifier makes no call
  - [x] First DROP, second raises `ProviderError`: the finding gates and nothing is disputed
  - [x] An answer with no decision line: the stage is `config_failure` and all its findings gate
- [x] An unexpected exception in a verify call propagates, and the finished stages are in the progress
- [x] After `merge_recipe`, a disputed finding is not in `ReviewResult.findings` and does not set the verdict
- [x] Success: tests pass, and Task 3's pins and the existing recipe tests pass

**Commit**: `feat: add verifiers to recipes, whose disputed findings stop gating`

---

## Part D — The shipped recipe and docs

## Task 16: Ship `haiku-line-pass-verified` (D6) — Effort 1
- [x] Create `data/recipes/haiku-line-pass-verified.yaml`: `haiku-line-pass` plus `verifiers: [sol-r, opus-high]`. A comment says it needs `OPENROUTER_API_KEY` and that no pipeline uses it by default.
- [x] Update the pins of the shipped recipe names: `SHIPPED` in `tests/benchmark/recall/test_recipe.py` and the "Known recipes:" text in `tests/pipeline/test_classification.py`
- [x] `tests/benchmark/recall/test_recipe.py`: the two recipes differ only in `name` and `verifiers`
- [x] Success: tests pass, and no file under `data/pipelines/` or `data/templates/` changed

## Task 17: End-to-end tests of the shipped recipe — Effort 2
- [x] Extend `tests/pipeline/actions/line_pass_support.py` so its script and context can run either recipe. Plain `haiku` answers both the line pass and the dedupe, and its call order depends on whether the dedupe makes a call.
- [x] `tests/cli/test_review_recipe.py`, through `sq review code`:
  - [x] One confirmed and one disputed CONCERN: the saved file has the verify rows and the "Disputed" row, and the disputed title is not under `## Findings`
  - [x] Review ingest of a saved file with a disputed finding records no disputed finding
  - [x] With no `OPENROUTER_API_KEY` the command exits 1 with no model call
- [x] `tests/pipeline/actions/test_dispatch.py`: the reviser's findings block holds the confirmed finding and not the disputed one
- [x] `tests/pipeline/actions/test_review_recipe.py`, through the executor: a review loop with `until: review.pass`. Its first round keeps a confirmed CONCERN and its second round has only disputed ones. The loop completes after the second round.
- [x] Success: tests pass

**Commit**: `feat: ship the haiku-line-pass-verified recipe`

## Task 18: Docs and CHANGELOG — Effort 1
- [x] `docs/PIPELINES.md`, "Recipe reviews":
  - [x] Add `haiku-line-pass-verified` to the shipped recipes, with its key requirement and that no pipeline uses it by default
  - [x] Add `verifiers` to the key descriptions, beside `keep_categories` and `dedupe`: what is sent, the rule that every verifier must dispute, what happens to a disputed finding, and that a failed verifier leaves findings gating
  - [x] Add to the refusals: no diff, a verifier with no tools, a missing key, and `verifiers` with `combs`
  - [x] Say that `sq benchmark recall run` refuses the recipe and what the `disputed counted as kept` flag means
- [x] `CHANGELOG.md`, `[Unreleased]` → `### Added`: the recipe, what it does and how to select it; the `verifiers` key
- [x] Success: the docs name no number from D8, which is not measured yet

**Commit**: `docs: describe recipe verifiers and haiku-line-pass-verified`

---

## Part E — Measurement (D8)

Work in `project-documents/user/reference/review-recall-results/20261122-martian/` (below, `martian/`). Outside the repository, work in `~/.config/squadron/martian-20261122/` (below, `$WORK`), not in `/tmp`: macOS empties files there. Stay on the slice branch while reviews run, because `.venv/bin/sq` runs the checked-out code. The spend is pre-authorized. Every step here can be stopped and run again.

## Task 19: Repoint the sandboxes — Effort 1
- [x] `setup.py`: skip a case only when its sandbox holds the case's `base_local` commit (`git cat-file -e`). Today it skips when the directory exists, and the directories `cases.json` names under `/private/tmp` exist but are empty.
- [x] `cases.json`: set each case's `sandbox` to `$WORK/martian-work/sandbox/<name>`, as an absolute path, and its `base_local` to the full SHA of that sandbox's `HEAD~1`. That copy was checked on 20261214: 50 repositories of two commits, whose `git diff --shortstat HEAD~1 HEAD` equals the case's `diffstat`.
- [x] Success: for all 50 cases the base commit exists in the sandbox and the diffstat matches

If that copy is damaged, `python3 setup.py $WORK/martian-work` rebuilds the missing sandboxes and rewrites `cases.json`.

## Task 20: The run scripts — Effort 2
- [x] `run_review.sh`: add the variables of D8
  - [x] `SQ`: the path of the `sq` to run; unset, the installed path it has today
  - [x] `REVIEW_CASES`: the cases file to read; unset, `cases.json`
  - [x] `REVIEW_SAVE`: after the run, write the review's Recipe section to `out/<case>-<label>-<n>.md`. `--no-save` stays. The section is the log's text from its last line that is exactly `## Recipe` to the end. Export `COLUMNS=100000` for the `sq` call so no table row is wrapped. Write to a temporary name and rename it.
  - [x] With `REVIEW_SAVE` set, a case is done only when its `.json` and its `.md` both exist and are not empty, so a run killed between the two is run again. A log with no Recipe section is reported as `NO OUTPUT`.
- [x] `batch.py`: read `REVIEW_CASES` too. With `REVIEW_SAVE` set, count a case as having output only when both files exist.
- [x] `convert.py`: add the option `--disputed`. It adds the rows of the review's "Disputed" table to the entry, as comments with the row's location and title. Undo the cell escaping; `rich` prints `\[` as `[`, so accept both. A review with no `.md` is left out and reported, like a missing `.json`; an `.md` with no "Disputed" table adds no row.
  - [x] Take the option out of the arguments before the positional ones are read by index: left in, it is read as the category list and drops every finding. Any other argument that starts with `--` is an error.
  - [x] Write `benchmark_data.json` to a temporary file beside it and rename it, so a killed run leaves the harness data whole
- [x] Success: with none of the new settings, `convert.py` on a copy of the harness data gives the same entry for `haiku-line-pass` as before the change; with `--disputed` on a label that has no `.md`, it reports every PR as left out

**Commit**: `chore: repoint the benchmark sandboxes and record disputed findings in the run scripts`

## Task 21: One review, then all 50 — Effort 2
- Note: run in chunks of 8 at 8 jobs (`REVIEW_CASES` chunk files in `$WORK/chunks`), because a foreground command is limited to 10 minutes. 50 of 50 complete, no failed verify stage, no rerun. The first sandbox (cal.com-ca8087) already had a disputed finding.
- [x] Run one sandbox with `SQ=<checkout>/.venv/bin/sq`, `REVIEW_SAVE=1` and the alias `haiku-line-pass-verified`. Check its `.md`: verify rows, one line per table row, and a reason from each verifier in each "Disputed" row. If it has no disputed finding, run further sandboxes until one has.
- [x] Run the rest with `batch.py haiku-line-pass-verified 4` and the same settings. A rerun continues where it stopped.
- [x] Look at every `.md` that says `complete: no` or has a failed verify stage. Delete that review's two output files and run it once more. If it fails again, keep it and name it in RESULTS.md.
- [x] Success: 50 `.json` and 50 `.md` files for the label

**Commit**: `docs: add haiku-line-pass-verified reviews of the 50 public PRs`

## Task 22: Judge both entries and compute the numbers — Effort 2
- [x] The harness is `$WORK/martian-dl/harness/offline`. Its `results/anthropic_claude-sonnet-4.5/` is older than `martian/harness-results/`: copy the three result files from the repository into it before the first judge run only. Before any later copy in that direction, check that the harness does not already hold the new entries.
- [x] Add the entry `sq-verified-t`: `convert.py` with the label, `-`, `CONCERN,FAIL` and `title`. Add `sq-verified-all-t`: the same with `--disputed`.
- [x] Run `judge.sh` for each entry with `anthropic/claude-sonnet-4.5`. Check that both entries hold all 50 PRs, and copy the three result files back to `martian/harness-results/`.
- [x] Write `martian/e11.py` in the form of `e10.py`. From the judge results and the `.md` files it prints:
  - [x] Recall and precision of both entries on the strict profile, with hits, false flags and critical plus high found
  - [x] How many findings were sent to the first verifier and how many were disputed, from the verify rows of the stage tables
  - [x] The verify stages' summed cost, per verifier, and how many of them were unpriced
  - [x] Each disputed finding that matched a golden comment of any type, traced by closest title as `e10.py` does: PR, title, the golden comment and its severity, and each verifier's reason
- [x] Success: the disputed findings `e11.py` counts equal the rows of the "Disputed" tables

If a PR is missing from an entry after a second `judge.sh` run (an upstream failure, as getsentry/sentry#93824 on 20261207), keep the result and name the PR in RESULTS.md.

**Commit**: `docs: add the judged results of haiku-line-pass-verified`

## Task 23: Run the ten original cases — Effort 2
- Note: run in chunks of 5 (some reviews took over 9 minutes). 30 of 30 complete, no failed verify stage, no rerun. All 30 records are in `$WORK/ten-cases-store`, none in the shared store.
- [x] Write `martian/ten-cases.json` in the shape of `cases.json`, with `name`, `sandbox` and `base_local`, for the ten cases listed under `## Cases` of `user/reference/review-recall-cases.md`, without Batch 2. Take `repo`, `base` and `head` from the case files in `user/reference/review-recall-cases/`. `sandbox` is `$WORK/ten-cases/<case>`.
- [x] For each case, add a detached worktree of its repository at `head` in that directory, unless it is already there (`git worktree list`). Do not touch the repository's own working tree or branches.
- [x] In each worktree, set the project config key `metrology.store_dir` to `$WORK/ten-cases-store`, so these reviews do not enter the real-work report
- [x] Run `batch.py` with `REVIEW_CASES` set to `ten-cases.json` and Task 21's settings, for `RUN` 1, 2 and 3. Treat incomplete reviews and failed verify stages as in Task 21.
- [x] Success: 30 `.json` and 30 `.md` files; the shared metrology store has no new record from these runs

**Commit**: `docs: add haiku-line-pass-verified reviews of the ten original cases`

## Task 24: Label the ten cases' findings — Effort 3
- [x] Write `martian/ten-cases-labels.json`: one entry for every CONCERN and FAIL finding and every disputed finding of the 30 reviews, with case, run, title, whether it was disputed, its label and a one-line reason
  - [x] The label is a bug id of the case (a hit), `adjacent`, `real`, `style` or `wrong`, by the rules under "Scoring" in `user/reference/review-recall-runbook.md`
  - [x] Read the cited code in the case's worktree before labelling. Do not take a verifier's reason as the answer.
- [x] Write `martian/e12.py`. It checks that every finding has exactly one label, then prints recall (known bugs hit, of 14 per run) and precision (hits, `adjacent` and `real`, over all labelled), each with and without the disputed findings. It lists every disputed finding with its label and reasons, and prints the sent and disputed counts and the verify cost as `e11.py` does.
- [x] Remove the ten worktrees with `git worktree remove --force`, and run `git worktree prune` in each repository
- [x] Success: `e12.py` reports no unlabelled finding, and `git worktree list` in each repository shows none of them
- Decided: the findings labelled are each review's JSON `findings` and its Disputed rows; the category-filtered "Not gating" rows are neither gating nor disputed, so they are not labelled.

**Commit**: `docs: label the ten original cases' findings`

## Task 24a: A verifier's reason keeps its first characters — Effort 1
- [x] Added while writing Task 25: `parse_decisions` stripped every leading backtick and hyphen from a reason, so the Disputed table showed `ms-align-items` for `` `-ms-align-items` ``. The parser is slice 430's, but this slice is the first to show the reason in a review file. Verdicts and measured numbers are unaffected; the stored reviews keep the clipped text.
  - [x] Trim only the verdict word's closing markup and the separator; test the four forms

**Commit**: `fix: keep leading backticks and hyphens in a decision's reason`

## Task 25: Record the result — Effort 2
- [x] `martian/RESULTS.md`: add a section headed with the date, as the 20261207 and 20261208 sections are, holding everything D8 lists. For both case sets that includes the sent and disputed counts and the verify stages' cost. Put the stored vote prediction (design § Value) beside the measured counts.
  - [x] Say that the ten cases' labels are an agent's and were not checked by a person
  - [x] Say that this is one run of the public set with one judge model, and that the two entries were judged in separate calls
- [x] `user/reference/review-recall-results/ANSWERS.yaml`, one level above `martian/`: add one answer with the numbers, its confidence, caveats and evidence, and update `meta.updated`. Do not change `recommendations`: that is the Project Manager's.
- [x] `martian/README.md`: add the new files and settings
- [x] Success: each number in the section comes from the output of `e11.py` or `e12.py`, and `ANSWERS.yaml` parses

**Commit**: `docs: record the measured result of haiku-line-pass-verified`

---

## Part F — Live check and validation

## Task 26: A live pipeline run — Effort 2
This is the design's walkthrough step 2.
- [x] In `$WORK/loop-check`, make a small git repository: one Python module with a planted bug, a test file, and an issue text file that describes the bug, all committed
- [x] From that directory, with the checkout's `.env` loaded, run `<checkout>/.venv/bin/sq run fix-reviewed` with the params `issue=1`, `issue-file=<file>`, `commit-to=current` and `review-model=haiku-line-pass-verified`, and `--max-cost 5`
- [x] Check that the run completes and that the review file it wrote has the verify rows
- [x] If a revise round ran, check that its prompt holds no title from the "Disputed" table
- [x] Write one line under this task with the run id, the verdicts and whether a revise round ran
- [x] Success: the run is `completed`
- Result: `run-20261214-fix-reviewed-ab9d99da` completed; fix-0 PASS, so no revise round ran (no revise prompt to check). The review file has the four verify rows; no finding was CONCERN, so no verifier was called. `sq run` takes the issue as the target argument (`sq run fix-reviewed 1 ...`); `--param issue=1` is refused.

When the first review passes, the loop is skipped and there is no revise prompt to read. That is a valid result; Task 17 covers the prompt and the loop.

## Task 26a: One trim rule for both decision-line forms — Effort 1
- [x] Found by Task 27's walkthrough review of `a16d35cf`: a trailing-verdict line still lost a reason's opening backtick, and `KEEP -- reason` kept the `--`. Its third point (leading emphasis kept) is intended.
  - [x] Trim only separators and markup standing alone before one; test both line forms

**Commit**: `fix: trim a decision's reason the same way for both line forms`

## Task 27: Final validation — Effort 1
- [x] Walkthrough step 1: `.venv/bin/sq review code --diff HEAD~1 --model haiku-line-pass-verified -v`, with `OPENROUTER_API_KEY` set, on a range that changes code (use `--commit <sha>` if `HEAD~1` does not). Expect the verify rows in the printed Recipe section. This is a check of the command, not the slice's code review, which the pipeline runs.
- [x] Walkthrough step 3: read the new section of `martian/RESULTS.md` against the last Functional Requirement of the design
- [x] `ruff format --check`, `ruff check` and `pyright` are clean, and the full test suite passes
- [x] `git diff --stat` against the fork point shows no change under `src/squadron/data/pipelines/` or `src/squadron/data/templates/`
- [x] Check off each success criterion in the slice design that its task's check has confirmed
- [x] Success: every box above is checked

**Commit**: `docs: close out slice 953 tasks`
