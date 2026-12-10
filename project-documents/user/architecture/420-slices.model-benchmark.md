---
docType: slice-plan
parent: 420-arch.model-benchmark.md
project: squadron
dateCreated: 20261104
dateUpdated: 20261207
status: not_started
---

# Slice Plan: Model Benchmark

## Parent Document
`420-arch.model-benchmark.md` — Architecture: Model Benchmark

## Planning Context
Architecture-level. The architecture went through two review rounds and lists six anticipated slices. This plan keeps their order and splits two of them, each of which had more concerns than one slice should carry:

- **Fix cases and qualification** becomes a sandbox-and-case-record foundation (421) and fix-case qualification ending at the yield report (422). The sandbox environment, the scrubbed producer environment and the test-level suite runner are shared by fix cases, slice cases, replay and grading. Building them first lets the agent-auth check report its answer before anything depends on it.
- **Implementation replay and grading** becomes a producer-only replay runner (424) and the grader with the paired report (425). After 424, replays produce records and diffs. After 425, those records have grades.

The fix-case path stays the keystone (421 → 422 → 423 → 424 → 425). It is the cheapest objective unit and the first to exercise the sandbox, environment and grader end to end.

---

## Foundation Work

1. [x] **(420) Effort Audit Across Dispatch Paths** — Every dispatch path (SDK pipeline session, one-shot runners, OpenAI-compatible, review) sends the alias's effort when the alias has one, or records that it could not. Every usage record carries the effort actually sent, or a recorded "not sent". It never carries the alias's configured value as a stand-in.
   - **Value:** Without this, effort rows in any benchmark report mean nothing. It also fixes whatever the audit turns up.
   - **Success Criteria:**
     - There is an inventory of every dispatch path, showing whether each sends effort and records it.
     - Every path that can send effort sends it, and a test per path checks this.
     - A path that cannot send effort records "not sent", and a test checks that too.
     - Usage records and config identity carry the effort sent, so two runs that differ only in the alias's effort label but sent the same effort count as one config.
   - **Dependencies:** none in this initiative (#216 fixed in 0.24.19).
   - **Interfaces:** Provides effort-sent on usage records and in config identity. All later slices read it.
   - **Risk Level:** Low
   - **Relative Effort:** 2/5

2. [x] **(421) Benchmark Sandbox and Case Record** — The shared base for cases, replay and grading:
   - The case and case-set record types in the 320 store. A case is identified by its content: start commit, task text, hidden and superseded test sets, exclusion list and grader commands. A case set is a named, versioned list of case ids. These are optional sibling payloads, keyed on `ProjectId`, with no migration.
   - Sandbox environment resolution on top of 177's history-free sandbox: install the project at the start commit and record an environment identity (lockfile hash, tool versions).
   - The scrubbed producer environment: no GitHub credentials, squadron and agent config directories redirected, `PATH` with the sandbox environment first and no user tool installs. This includes the check that agent auth still works with the config directory redirected.
   - The Python adapter's test-level suite runner, which reports pass, fail or error per pytest node id and tells a collection or import error apart from an assertion failure.
   - **Value:** Developer and architectural enablement. Every later slice runs on it. If agent auth fails under the redirected config, that shows up here.
   - **Success Criteria:**
     - Case and case-set records write to the store and read back. Changing any part of a case's content identity produces a new case id.
     - A sandbox at a historical squadron commit installs its own dependencies and records its environment identity. A lockfile that no longer resolves fails with that reason instead of falling back.
     - A producer process started in the scrubbed environment has no GitHub credentials, and its `PATH` excludes the user's tool installs. The installed `sq` cannot be reached from inside a squadron sandbox.
     - The auth check gives a definite yes or no for each agent provider used by the benchmark. A no is reported, not worked around.
     - The suite runner returns per-node-id results and classifies failures into assertion failure, project-code exception, and collection/import/missing-symbol error.
   - **Dependencies:** [420]; 177 sandbox, 320 store.
   - **Interfaces:** Provides the case and case-set records, the sandbox environment with its environment identity, the scrubbed producer environment, and the language-adapter seam with its Python implementation of the suite runner. Consumes 177's sandbox and 320's store.
   - **Risk Level:** High (installing dependencies in a sandbox from code in history, and auth under redirected config, are both first decided here)
   - **Relative Effort:** 3/5

---

## Feature Slices (in implementation order)

3. [x] **(422) Fix Case Qualification and Yield Report (keystone)** — Candidate discovery from commits that close an issue and add tests. Each candidate gets:
   - Frozen issue text, captured when the case is created.
   - Per-test hidden and superseded sets, taken from the reference diff.
   - The Python fairness rule: test-first at the parent, reaches project code only through what packaging declared at the parent, and does not patch project code. A check that cannot decide excludes the case.
   - Qualification run several times: the reference grade and the parent's test-first check. Tests that disagree across runs go on the case's exclusion list.

   Qualification records are keyed on environment identity, and a case whose environment differs is re-qualified. The slice ends at a yield report: qualified count per project and excluded count per reason, plus whether that count can separate two configs under the paired statistic. That answer decides whether fix cases are pooled across cf projects or slice cases (426) move ahead.
   - **Value:** Developer value. The first measured answer to "can this project be benchmarked on fixes, and how many cases does it give?"
   - **Success Criteria:**
     - Discovery runs on any cf project's history with no per-project configuration and produces fix-case candidates.
     - Each candidate's issue text is frozen into the case, so a later issue comment does not change the case.
     - Hidden and superseded sets list individual node ids, including `conftest.py` fixtures the fix added.
     - Each of the three fairness checks has tests with qualifying and disqualifying examples taken from squadron's real fix commits, including a crash fix that qualifies and a patched-internal test that does not.
     - Every rejected candidate has a recorded reason. No candidate is silently dropped.
     - Repeated qualification puts flaky tests on the case's exclusion list, and that list is part of the case's content identity.
     - The yield report runs on squadron and on at least one other cf project and states the separability answer.
   - **Dependencies:** [421]
   - **Interfaces:** Provides fix cases, versioned fix-case sets, qualification records and the yield report. Consumes 421's records, sandbox and suite runner.
   - **Risk Level:** High (the fairness rule's boundary trace, and yield that may be low)
   - **Relative Effort:** 4/5

4. [x] **(423) Fix Pipeline** — `sq run fix <issue>` as a production pipeline that follows the guide's fix rule: a failing test, the change, the gates, a commit to the target. It can run in a sandbox with frozen issue text passed in instead of fetched, needs no GitHub access there, and commits to the sandbox's branch.
   - **Value:** User value on its own, since fixes are done interactively today. It is also what fix cases replay.
   - **Success Criteria:**
     - `sq run fix <issue>` on a real issue produces a failing test, a change that makes it pass, passing gates and one commit on the target.
     - Given frozen issue text, the pipeline runs with no GitHub access and commits to the current branch.
     - The pipeline runs under `pipeline.max_cost_usd` and `--max-cost` like any other pipeline.
     - CLI and slash command give identical results.
   - **Dependencies:** [422] (`CodeHost.get_issue` and the issue renderer, for fetched issue text only; file mode needs nothing from 422).
   - **Interfaces:** Provides the `fix` pipeline and its issue-text input. Consumes the existing executor and cost cap.
   - **Risk Level:** Medium
   - **Relative Effort:** 3/5

5. [x] **(424) Producer-Only Replay Runner** — A new `sq run` producer-only mode that runs only a pipeline's producer step (`implement` from `P6`, the `fix` pipeline's step) with its embedded review stripped: same prompt, same dispatch, same commit, no review action and no verdict, then stop. On top of that, the benchmark runner takes a case set × configs × sample count and, for each run:
   - opens a sandbox at the start commit;
   - runs the producer in the scrubbed environment;
   - scans the transcript for leak paths and for `git`/`gh` calls against other repos;
   - writes one replay record with the diff in a content-addressed sidecar file.

   The run refuses to start without both a per-pipeline cap and a run-level cap, states its dollar bound before any dispatch (including one-pipeline overshoot), and stops at the run-level cap, marking the run partial. A rerun skips (case, config, sample) runs that already have records, detects orphaned sandboxes, and marks an interrupted run as interrupted. Producer-caused absences (crash, cap, no commit) and leak-caused absences are recorded with their kind.
   - **Value:** Developer value. Configs produce comparable implementations on identical work, under a stated spend limit.
   - **Success Criteria:**
     - Producer-only mode on `P6` runs the `implement` step's prompt and dispatch, commits, and stops with no review, close-out, DEVLOG or merge. No pipeline YAML or prompt is copied to do this.
     - A benchmark run with either cap missing refuses to start and names the missing cap.
     - The stated bound appears before the first dispatch. Hitting the run-level cap stops dispatching, keeps every record written, and marks the run partial.
     - A planted read of a known leak path in a test transcript marks the run leaked and ungraded. A clean run is recorded as "no leak detected".
     - Diffs are stored as sidecar files referenced by hash, and records stay small.
     - Rerunning an interrupted benchmark skips completed runs and reports orphaned sandboxes.
   - **Dependencies:** [421, 422, 423]
   - **Interfaces:** Provides producer-only mode on `sq run`, the benchmark run command, replay records and diff sidecars. Consumes cases (422), the fix pipeline (423), `P6`, the sandbox and scrubbed environment (421), and 947's cap.
   - **Risk Level:** High (stripping the embedded review without forking the step, and leak detection)
   - **Relative Effort:** 4/5

6. [x] **(425) Grading and Paired Report** — The grader runs after the producer finishes, in a fresh sandbox rebuilt from the start commit plus the producer's diff, with its own commands. It:
   - injects the hidden set without removing producer tests, renaming on a clash and recording it;
   - runs the start commit's suite minus the superseded set and the exclusion list;
   - runs the producer's new tests as a separate signal;
   - restores tool config by section from the start commit, and reinstalls (recording that it did) if dependencies or the lockfile changed;
   - counts edits to existing tests or config and added `# noqa` / `# type: ignore`;
   - runs lint and type checks, takes a 400 snapshot, and runs one fixed code-review config whose findings are normalized the way 400 ingests them.

   Harness-caused absences (environment, grader timeout, leak) drop the case from every config. The report gives the per-case pass fraction, paired per-case differences with a paired bootstrap interval ("not distinguishable" when it spans zero), then review findings against 320's noise floor, then cost, turns and time, all with n. Review-finding columns are flagged as coming from an unmeasured reviewer until 427 has data for the grading config. A small first run measures how many samples and cases it takes to separate two configs. Grading is its own command with its own cap and printed bound (D9), and a benchmark's total spend is the run's cap plus each grade invocation's cap.
   - **Value:** Developer value. The first objective answer to "does config X implement fixes as well as config Z, and at what cost?"
   - **Success Criteria:**
     - The reference fix, graded like a replay, passes. A replay that edits a test, adds a suppression or changes `[tool.*]` config is counted, and the edit does not change the grade.
     - Superseded tests are not counted as regressions. Hidden tests are injected with clashes renamed and recorded.
     - Config-caused absences count as fails for that config. Harness-caused absences drop the case from every config. The report counts both kinds.
     - Two configs on the same cases get a paired interval, and a pair whose interval spans zero is shown as not distinguishable, not ranked.
     - No composite score is computed anywhere.
     - The sample-count measurement from a small run is recorded and shown in the report.
   - **Dependencies:** [424]; 400 snapshots and finding normalization, 320 noise floor.
   - **Interfaces:** Provides grade records, the grader identity and the benchmark report. Consumes replay records (424), the suite runner (421), 400 snapshot and normalization, 300's code-review template.
   - **Risk Level:** Medium
   - **Relative Effort:** 4/5

7. [x] **(426) Slice Cases** — Cases from 400 slice-range records: the fork commit is the start, the design and task file at the fork are the task, and the slice branch tip (`tip_sha`) is the reference, so a merge landing does not bring in unrelated work. They have no hidden set. The superseded set comes from the reference diff. They are qualified with the same environment-keyed records. Slice cases are graded on regressions, check and snapshot deltas and review findings. Before judging, diffs are normalized (DEVLOG, CHANGELOG, task files, review files and slice documents dropped). The 177 pairwise judge then compares replay diffs within a case, Bradley-Terry ranks configs, and the reference appears as a reference line, not a ranked config. Diffs too large for the judge's context follow a stated rule, never silent truncation.
   - **Value:** Developer value. Benchmarks the full-slice implementation work where most P6 spend goes.
   - **Success Criteria:**
     - Slice cases build from squadron's 400 slice ranges with recorded exclusion reasons.
     - Replays of slice cases run through producer-only `P6`, and grading reports them in a table separate from fix cases.
     - The judge sees only normalized diffs. The reference is shown as a reference line.
     - Over-size diffs are handled by the stated rule and counted in the report.
   - **Dependencies:** [425]; 400 slice-range records, 177 judge.
   - **Interfaces:** Provides slice cases, slice-case sets and pairwise results over diffs. Consumes 421–425 and 177's judge and aggregation.
   - **Risk Level:** Medium
   - **Relative Effort:** 3/5

## Measurement Slices (re-plan 20261115)

PM decision after 426. The replay stack (421–426) stays as built and gets no further work: each data point costs dollars and hours, and few cases qualify. These slices measure with what is cheap and already recorded. Two rules apply to all of them. No task runs against squadron's own history or needs hours; live checks use small fixture projects. Every measured run prints its cost bound first and stops at a cap.

11. [x] **(430) Real-Bug Review Recall** — The hand-run code-review benchmark (`user/reference/review-recall-runbook.md`, results in `user/reference/review-recall-results/`) as a command. A case is a real merged diff (repo, base, head) with the bugs a later fix commit or issue proved real. A reviewer config is a recipe: one or more reviewers run in parallel (fan-out), an optional pool to pick from at random, and zero or more comb stages that mark each finding KEEP or DROP. Each stage's output is stored once per case and run, and a recipe is scored from stored outputs wherever no new call is needed (a union for fan-out, the member mean for a pool, stored comb decisions). Reviewers run as they are used, with tools, in 421's history-free sandbox at `head`, so the later fix cannot be read. The report gives known-bug recall, finding counts, graded-real share and cost per recipe, with the number of cases and runs.
   - **Value:** User-facing. Answers "which code review setup, and is a replacement better or worse" with a repeatable command. The recipe that wins becomes the pipeline review step's configuration.
   - **Success Criteria:**
     - The existing cases and their known bugs load as stored cases. A new case is added as a record, not as code.
     - The existing hand-run results import as stored stage outputs, and the report reproduces the hand-run recall table for haiku-xhigh, sol, sonnet-high and sonnet from them with no new calls.
     - A recipe of two reviewers plus a comb is scored from stored single-review and comb records.
     - `run` prints its cost bound before the first call, stops at its cap with exit 2, and resumes.
     - The rule for when a finding hits a known bug is stated and tested. Findings it cannot decide are listed for a person and not counted.
     - The first recipe is committed and ready, and the PM runs it after the slice (it takes over an hour serially, so no task runs it): haiku-xhigh and sol in parallel, then a luna comb, then an opus-high comb (RESULTS.md section 5: opus-high combing haiku-xhigh kept all 6 of its known bugs at 86% real, and combing sol kept all 5 at 92%). The comb prompt is a first draft and is versioned with its records.
   - **Dependencies:** [420, 421, 424, 425] (effort sent, sandbox and scrubbed environment, leak scan, record store, cap and bound code); 402 normalized findings.
   - **Interfaces:** Provides stored real-bug cases, per-stage review and comb records, recipe scoring and the recall report. Consumed by 432.
   - **Follow-up outside this slice (#369):** shipped code-review defaults (P6, implement, implement-plan) are haiku-xhigh alone, because a pipeline review step takes one model. Once the first recipe's live run holds up, #369 lets the step name a recipe (haiku-xhigh + sol, opus-high comb) and makes it the default.
   - **Risk Level:** Medium (the hit rule; the graded-real share is agent-graded and needs a human-checked sample)
   - **Relative Effort:** 3/5

12. [x] **(431) Implementation Report from Run Records** — ⏪ Dropped 20261123. `sq stats producers` already reports first-review verdicts, revise rounds, accepted/failed and cost per producer config for design and tasks. The one part it lacks, an implement phase, is #397. Never designed or implemented.

13. [x] **(432) Document Review Recall from Real Corrections** — ⏪ Dropped 20261123. The hand runs answered its question three times (`review-recall-results/RESULTS.md` sections 16-20, 22 and 23): haiku-xhigh reviews documents best for the money, and the 2026-11-21 review templates changed more than any choice of model. What is still unknown about document reviews is how many of their findings are real, and this slice did not measure that. The known-defect check before a review change ships stays as #383. Designed and cut down after three failed design reviews; never implemented.

14. [x] **(433) Model Answers Report** — ⏪ Dropped 20261119. `review-recall-results/SUMMARY.md` and `ANSWERS.yaml` already give the per-category answer with its evidence and confidence, updated by hand when data changes. Real-work recipe rows come from `sq benchmark recall report --real-work` (434).

15. [x] **(434) Recipe Reviews in Pipelines** — A pipeline review step takes a 430 recipe by name in place of one model (`review-model: haiku-solr-luna-opus`). Its reviewers run on the real work, its combs filter their findings, and the kept findings (plus the uncombed NOTE and PASS findings) become the review the step acts on: one verdict, one review file, the same revise loop. Each stage's output, cost and kept/dropped decisions are recorded in the metrology store, keyed by run id, so every real P6 run that uses a recipe also leaves a record of it. Stages run one after another (#372). Can be built alongside 431.
   - **Value:** User-facing. Real slices get a review whose comb cuts the noise the reviser has to chase (430's live run, 20261118: no recipe found more bugs than haiku-xhigh alone, but haiku-solr-luna-opus halved the findings and cut those matching no known bug from 229 to 95). Recipe cost, revise rounds and finding counts then come from real work with no hand-run benchmark.
   - **Success Criteria:**
     - A pipeline's `review-model`, a step's `review.model` and `sq review --model` accept a recipe name; a single model alias works as before. A name that is neither fails before the run starts. A pool recipe is refused: its random pick could change the verdict between revise rounds (amended 20261118).
     - The review step's findings are the recipe's kept findings, and its verdict comes from them by the existing verdict rule. A revise round reruns the whole recipe.
     - A reviewer or comb stage that fails is reported in the review and the run record, never silently dropped from the merge.
     - Per-stage findings, kept/dropped decisions and cost are stored in the metrology store, keyed by run id, and readable by 430's report and 431.
     - The same recipe gives the same result shape from the CLI and slash commands. (Squadron has no MCP review tool; amended 20261118.)
   - **Dependencies:** [430, 425] (425 for content sidecars); review step dispatch.
   - **Interfaces:** Consumes 430's recipes and comb stage. Provides per-stage review records on pipeline runs that 431 reads.
   - **Risk Level:** Med (the merged verdict and how a failed stage affects it)
   - **Relative Effort:** 3/5

16. [x] **(435) Repeated Reviewers and Finding Dedupe** — Reduced 20261123 (PM). A recipe can run the same reviewer more than once on one review (`repeat: 2`), and duplicate findings across the repeats are merged into one before the review is written. The measuring this slice was added for is done from stored data (`review-recall-results/RESULTS.md` sections 22 and 23): two haiku-xhigh runs on a document together find 68 of 78 flaws against 57 to 62 for one, different reviewers beat repeats of one, and votes rank findings but do not filter them. On code the line-pass pair (437) took the gain. What is left is the feature, for the document review gate.
   - **Value:** User-facing. The document review gate can run haiku-xhigh twice, for about $0.33 more a review, without sending the reviser the same finding twice.
   - **Precondition (met 20261129, PM directed the slice):** the share of document-review findings that are real. The labeling pass in [#402](https://github.com/ecorkran/squadron/issues/402) answers it for the findings that gate: of 51 FAIL findings from nine design and task loops that paused at FAIL, 43 were true, 8 partly true and none false, and 32 of the 36 raised after a document's first review were already in the first draft. The labels come from one Sonnet pass and cover FAIL findings only; the real share of CONCERN findings is still not measured (SUMMARY.md, "What we cannot say").
   - **Success Criteria:**
     - A recipe declares a repeat count per reviewer, and each repeat is stored as its own stage output.
     - Repeat outputs pass through a dedupe step that merges findings naming the same issue, so a duplicate reaches the review once. The report gives findings per review before and after dedupe.
     - The dedupe method is checked against 430's stored labels before it ships: findings labeled HIT for the same bug should merge, and findings labeled HIT for different bugs of one case must not. Candidates: file location alone; location plus sentence embeddings with a similarity threshold (as in the PM's [embedding-cluster](https://github.com/ecorkran/embedding-cluster)); location plus a cheap model grouping the findings. Checked 20261129 (`review-recall-results/20261129-dedupe/README.md`): plain haiku grouping the findings of two haiku-xhigh runs on the 43 stored documents merged 46 of 56 same-flaw pairs and 0 of 81 different-flaw pairs, 35.0 findings a document to 23.5. Location alone had merged 31%. The design uses the model.
     - `sq review --model <recipe>` and a pipeline `review-model` accept a recipe with repeats and give the same review (434).
   - **Cut 20261123:** the vote filter (`min_votes`), and the report comparing ×1, ×3 union, ×3 vote and combed recipes.
   - **Dependencies:** [430, 434].
   - **Interfaces:** Extends 430's recipe file and stage identities, and 434's recipe review.
   - **Risk Level:** Med (dedupe quality: two findings in different words about one bug must merge, two bugs in one file must not)
   - **Relative Effort:** 2/5

17. [x] **(436) Focused and Sequential Reviewers** — ⏪ Dropped 20261123. The focused shape is what 437 built: a reviewer entry with its own rules file and tools setting, and the line pass is one. The sequential shape (a reviewer asked only what the earlier stages missed) was never measured, and nothing measured since argues for it. Never designed or implemented.

18. [x] **(437) Line-Pass Pair as the Code Gate** — The code review gate becomes two reviewers run as one recipe: haiku-xhigh with tools, as today, and a line pass (plain haiku, no tools, with a rules file that tells it to read the changed lines of the diff for slips). Their findings merge into one review, and a category rule says which findings set the verdict: the behavior categories (`correctness`, `security-hygiene`, `error-handling-observability`, `consistency-rot`, `type-contract-debt`). Added 20261123 from the public-benchmark runs of 20261122 (`review-recall-results/20261122-martian/RESULTS.md`): judged as one entry, in two runs, the pair scored 69.1% and 66.9% recall at 33.4% and 34.8% precision for $0.13 a review. haiku-xhigh alone scored 64.7% and 59.7% at 25.7% and 23.8% on the same two runs, and fable-high alone 64.0% at 27.5% for $1.43 a review. A recipe today is a list of reviewer names plus combs, so it cannot describe this pair. The slice adds:
   - A reviewer with its own options: no tools, and a rules file sent with the review's other rules, after them (amended 20261123, design D3; `sq review --rules` places its file earlier).
   - A category filter that makes no model call and marks each finding kept or not by its category. It is a recipe key, not a stage (amended 20261123, design D5), and is refused together with combs (#392).
   - The line-pass rules file and the pair recipe, shipped in the package.
   - **Value:** User-facing. The code gate finds more real defects and raises fewer findings that match nothing, for a cent more a review. It is the best squadron entry measured and the first to beat haiku-xhigh alone on both recall and precision.
   - **Success Criteria:**
     - A recipe's reviewer is a name, optionally with `tools: false` and a rules file. Recipes written before this slice load unchanged. Both options are part of the stage identity, so a changed rules file or tools setting never reuses a stored output.
     - A category filter keeps or marks findings by category with no model call. The categories come from the one definition in `core/finding_categories.py`; a recipe that names an unknown category fails when it loads. What happens to a finding with no category is a stated rule with a test.
     - The filter is scored in 430's report like a comb: kept and not-kept per finding, and recall before and after.
     - From the stored 20261122 reviewer outputs, for a checked-in sample of the benchmark's PRs, the recipe's merged and filtered findings equal the hand-run entry's for those PRs. No model call.
     - `sq review code --model <recipe>` and a pipeline `review-model` give the same review. A line pass that fails is reported in the review and the run record (434's rule), never left out silently.
     - The shipped code-review defaults (`P6`, `implement`, `implement-plan`, `review.yaml`) name the pair recipe.
     - One full benchmark run of the built recipe is the PM's to start after the slice (50 reviews, about $6.50 on the plan, and about $3.60 of judging on OpenRouter). No task runs it.
   - **Not in this slice:** merging duplicate findings between the two reviewers (not planned: 435 merges two runs of one reviewer only, the case that was measured), and reviewers that read earlier findings (436).
   - **Dependencies:** [430, 434].
   - **Interfaces:** Extends 430's recipe file, stage identities and report, and 434's recipe review. Provides the per-reviewer rules file and tools option, which 436's focused reviewers use.
   - **Risk Level:** Med (the filter trusts the category each reviewer gives its own finding; a real defect filed under the wrong category does not set the verdict)
   - **Relative Effort:** 3/5

19. [x] **(438) Pause a Review Loop on a Parent Conflict** — Added 20261129 (PM), change 3 of [#402](https://github.com/ecorkran/squadron/issues/402). A slice design review loop pauses with a question for the Project Manager when a FAIL finding says the design contradicts its parent (the architecture or the slice plan) or a project rule. Today the loop sends that finding to the writer, who cannot settle it, and the rounds are spent: in #402's labeling the parent conflicts were the only findings that came back unfixed in a later round, three out of three. The slice adds:
   - A finding tag, `conflicts-with: <file>`, that the slice review template asks for, carried in the finding record and the review file.
   - A loop key, `on_parent_conflict: checkpoint`, set on the design loops of `P4`, `P45` and `P456`. A loop without the key behaves as today.
   - A pause kind of its own in the run outcome, with a question built from the tagged findings and no model call.
   - A resume that carries the ruling to the writer and to the reviews that follow in that run.
   - **Value:** User-facing. A planning run stops on the one kind of finding only the Project Manager can settle, with the question stated, instead of pausing two rounds later at FAIL with no question.
   - **Success Criteria:**
     - A slice review finding can carry `conflicts-with`; it is parsed leniently, stored in the finding record and the review frontmatter, and counts only when the named file exists in the project.
     - A loop with `on_parent_conflict: checkpoint` pauses before the revise round for a review that has a FAIL finding with the tag, and at exhaustion for a final review that has one. The run outcome reports the kind, the question and the review file.
     - `sq run --resume <id> --instructions "<ruling>"` runs the revise round with the ruling, and the reviews after it in that run are given the ruling. A resume with no instructions runs the round as today. Neither pauses again on the same review.
     - Loops without the key, code review loops and the batch pipelines are unchanged.
   - **Not in this slice:** task breakdown reviews and the tasks loops (every labeled conflict was in a design, and a task file that contradicts its design is the task writer's to fix), deciding which side is right, changing the parent document, the batch pipelines (`slices-plan`, `tasks-plan`), architecture reviews, and Amoeba answering the new pause kind (Amoeba's own work; until then the pause waits for the Project Manager).
   - **Dependencies:** [435], for the dedupe merge this slice extends; it also builds on the loop step, `--resume --instructions` (#249) and the run outcome document.
   - **Interfaces:** this slice adds the `conflicts-with` field and the rule that carries it through 435's dedupe: a merged finding takes the tag only from a FAIL member, so dedupe cannot change whether a loop pauses. Amoeba reads the run outcome's checkpoint kind and already keeps an unknown kind verbatim.
   - **Risk Level:** Med (a reviewer that tags too freely pauses runs that would have finished; one that never tags leaves today's behavior)
   - **Relative Effort:** 3/5

20. [x] **(427) Defect Attribution from Git History** — Added 20261129 (PM). The index is reused: the Reviewer Recall slice that held it was dropped 20261115 and never implemented. Answers "whose code needed fixing" from history already in git, with no replay, no sandbox and no model call. For each fix commit in a project, the lines it changed are traced with git blame to the commit that introduced them, and that commit's `Co-Authored-By` trailer names the model. The report gives, per model, the lines written, the lines a later fix commit changed, and the rate between them corrected for how long the code has existed. A survey on 20261129 counted about 14,850 commits in 14 of the PM's projects, about 10,300 of them with a model trailer and about 1,350 fix commits. Squadron alone has 2,881 tagged commits under 15 model names.
   - **Value:** User-facing. A ranking of writer models from all the recorded work, at no model cost.
   - **Success Criteria:**
     - One command takes one or more repository paths and prints, per model, the tagged commits, the lines written, the lines a later fix commit changed and the age-corrected rate, per project and pooled.
     - Commits with no model trailer are reported as their own group, never left out.
     - The command makes no model call and no network call, and writes nothing to the repositories it reads.
   - **Not in this slice:** a controlled comparison (428), writers whose commits carry no trailer, and reverts or rewrites that no fix commit names.
   - **Settled in design (20261201):** the trailer names the model of the session that committed, which in a pipeline run is the dispatched writer; the pipeline's own commit action writes no trailer, so its commits are in the no-trailer group (D1). A fix commit is one whose subject starts with a fix word (D2). The age correction is a fixed window, 30 days by default (D5). The command is `sq stats defects`.
   - **Dependencies:** none in this plan.
   - **Risk Level:** Med (the result is observational: models got different work at different times, so a difference in rate is a lead, not a controlled result)
   - **Relative Effort:** 2/5

21. [x] **(428) Head-to-Head Slice Comparison** — Added 20261129 (PM) as task-group cases; replaced 20261207 (PM). The benchmark stops qualifying cases and stops grading against tests. Every writer builds the same completed slice from the design and task file as they stood at its start, and a blind judge compares the results in pairs, with the code that was actually shipped as one more contestant. A case with a flaw (a spec that was revised later, something missing from the sandbox) is the same for every writer, so it adds noise and no bias, and it is kept.
   - **Why (20261207):** a month of work gave no answer to "which model writes the best code". Every filter was defensible alone and together they left almost nothing: fix cases kept 1 of 108, slice cases 9 of 15 with 4 of the 9 failing in the sandbox, and qualification took about an hour a candidate. The cases that survive are the simple ones: sonnet resolved 86% of the public set, which separates nothing. The test grade was also wrong on real work: on slice 946 it counted 7 and 33 regressions that were fakes the writers had correctly updated.
   - **Value:** User-facing. A ranking of writers on slice-sized work from the PM's own projects, and for each writer how often its result beats what was shipped.
   - **Deleted, not switched off:**
     - Hidden-test discovery, the fairness rule, hidden-test injection and hidden-test grading.
     - Slice qualification's sandbox stages (suite runs at the fork and the tip, the regression signal, flaky and superseded sets) and the re-qualification before each replay. A slice is a case when git shows a design and a task file at its start and a change to source code. A slice that landed more than once uses its first landing. Nothing else rejects it.
     - The regression grade as a pass or fail. The suite, lint and type counts of a result are measured and reported beside the ranking, and never remove a result from it.
     - The leak scan as a disqualifier. A flag is printed beside the replay in the report. The 20261207 flags were `gh issue create` and a `git` call in a temporary directory, neither a read of the answer.
     - The judge's refusal of a whole case when one replay is absent. An absent replay loses its own pairs, as a forfeit does today.
   - **Success Criteria:**
     - `sq benchmark slice-cases build --repo A --repo B` records each slice's landing itself and writes one set from several projects, with no model call and no suite run. The PM names the repositories; any Python project with completed slices can be one. Squadron, amoeba, trading-data and migratory alone yield more than 100 cases (the 20261207 survey found about 170 slices that landed once), and there are more repositories than those.
     - `sq benchmark run` replays a slice case with `P6`'s review and revise steps on, which is how the PM works. The commit the first review read is stored too, so the report gives each writer before and after review with no extra replay.
     - `sq benchmark judge` compares, for each case, every writer's result with every other writer's and with the shipped code, blind and in both orders. A pair whose two orders disagree is a tie, and the share of such pairs is printed as the judge's noise. The judge refuses to run when its model is one of the writers' models.
     - The judge gives its pick and up to five reasons. Each reason names one concrete difference and quotes the lines from each side that show it. The PM checks a sample of pairs by reading those reasons and excerpts, not the diffs: for each reason, is it true and does it matter, and then would the PM make the same pick. A pair takes minutes. The report prints how often the PM agreed with the pick and what share of the reasons were true.
     - `sq benchmark report` gives the ranking with intervals, each writer's win rate against the shipped code, the effect of review, cost per slice, and the measured counts and leak flags beside them.
     - A first ranking exists: 15 slices from at least two projects, the Claude models (sonnet, opus, fable and haiku), one sample each.
   - **Not in this slice:** writers that are not Claude models (the PM's question is about the Claude models on the Ultra plan; OpenRouter writers would also need a dollar cap that stops a dispatch and a higher turn limit), task-group cases (withdrawn), concurrent replays (Future Work 3), projects that are not Python (Future Work 1), the public set (429).
   - **Settled in design (20261207):** the case id formula is unchanged, so stored public cases and their results still load; fix cases, 426's slice cases, the qualification records and the old grades do not, and `sq benchmark prune-legacy` removes them (D2, D3). Fix cases are removed as a case kind (D4). A replay runs `P6` with a new `sq run --until revise-code`, so DEVLOG, merge and summary do not run (D5). A pair too large for the judge is not judged and is counted; the case's other pairs are judged (D8). The judge also compares each writer before review with itself after (D8). `sq benchmark slice-cases sample` draws the first ranking's 15 cases (D13).
   - **Departs from:** the architecture's fairness rule, its rule that the grade comes from the start commit's suite, its leak rule and "objective before opinion": the judge is now the result and the measured counts sit beside it. Also the 20261115 rule that no task runs against a project's own history. PM decisions 20261129 and 20261207.
   - **Dependencies:** [421, 424, 426, 429]
   - **Risk Level:** High (the result rests on a judge; the PM's blind sample is the check on it)
   - **Relative Effort:** 3/5

22. [x] **(429) Borrowed Public Cases** — Added 20261129 (PM). The index is reused: the Task Breakdown Review Recall slice that held it was dropped 20261115 and never had files. A case kind loaded from a public set of real repository issues that are graded by the repository's own tests (SWE-bench Verified is the candidate), so writer configurations can be compared on about 50 test-graded cases. Each configuration runs each case twice: the writer alone, as `--producer-only` does today, and with the fix pipeline's review steps left on. The slice adds a loader for the public cases, a sandbox for repositories that are not set up like the PM's projects, and grading by handing the recorded diffs to the public set's own grader.
   - **Value:** User-facing. Answers whether a cheap writer with the review loop matches an expensive writer alone, and what each costs per passing case.
   - **Success Criteria:**
     - A sample of the public cases loads as benchmark cases, each with its repository, start commit, issue text and the set's test lists.
     - `sq benchmark run` replays them under each configuration, loop off and loop on, and records the diffs.
     - Grades come from the public set's own grader, and the report gives the pass rate and the cost per configuration with paired differences.
   - **Precondition:** the set's environments are published as x86 Docker images. A one-case trial on the PM's arm64 Mac comes before the design; if the images do not run acceptably there, the slice is not designed. Trial run 20261202 on `sympy__sympy-20590`: passed (gold patch resolved in 26 s under emulation; the 4 GB image took 25 minutes to pull on that day's link). Design D1.
   - **Not in this slice:** slice-sized work, and absolute pass rates as a result (public cases can be in a model's training data; the loop-on against loop-off difference for one model is the result to read).
   - **Settled in design (20261202):** the fix pipeline ran nothing after the producer, so the design adds an optional `review` on the `fix` step and a `fix-reviewed` pipeline with `implement`'s revise loop; `fix` itself is unchanged (D4). A loop-on replay is the same record with an `arm` and a review-loop summary, under its own record id (D7).
   - **Departs from:** the architecture non-goal "No public or general-purpose benchmark. Cases come from the project's own history." PM decision 20261129.
   - **Dependencies:** [421, 423, 424, 425]
   - **Risk Level:** High (an outside harness and outside environments)
   - **Relative Effort:** 4/5

---

## Notes

**Key decisions made during planning:**
- **The keystone and the replay slice are each split in two.** As written in the architecture, each carried more than six concerns. The splits are at a data boundary (sandbox and records vs. fix-case qualification) and at a process boundary (producing a diff vs. grading it). Each half leaves a working, inspectable result.
- **The auth check lives in 421**, which builds the scrubbed environment, so a no stops the plan before 422 depends on it.
- **The fix pipeline (423) depends on 422 only for fetching issue text.** It comes right after 422 in the keystone order.
- **Reviewer recall (the first 427, dropped 20261115) needs 421 and 425.** It reuses 425's grading review and statistics instead of defining its own.

**Ordering decided by measurement:**
- 422's yield report decides what comes after 423. If qualified fix cases can separate two configs, the order stands. If not, either discovery is pooled across cf projects (422 already runs on any project) or 426's case-building part moves ahead of 424, and 424 and 425 are built against slice cases first.

**Re-plan 20261115 (PM decision):**
- Slices 427–429 are dropped and 430–433 added (section "Measurement Slices"). The design and task writer comparison stays with 177's `sq replay`; it needs no new slice.
- The live runs on squadron in 426 were deleted and replaced by end-to-end tests on a fixture project.

**Relevance review 20261119 (PM decision):**
- 433 dropped: the hand-maintained SUMMARY.md and ANSWERS.yaml do its job.
- 432's spike is done (82 flaws in 43 cases); the slice now makes document recall repeatable and covers architecture documents (#373).
- 436's scope waits on 435's results.

**Relevance review 20261123 (PM decision):**
- 431 dropped: `sq stats producers` does its job for design and tasks; the implement phase is #397.
- 432 dropped: the hand runs answered which model reviews documents, and the slice did not measure the open question (how many document findings are real). #387 closes with it; #383 keeps the known-defect check.
- 436 dropped: 437 built the focused shape; the sequential shape has no evidence for it.
- 435 reduced to repeat and dedupe for the document review gate. The vote filter and the comparison report are cut. Its design waits on the measured share of document findings that are real.

**Re-plan 20261129 (PM decision):**
- #376 (sonnet against opus-medium on the nine slice cases) is closed as not planned: two neighbouring models on five usable cases answer too little for what the replays cost.
- 427, 428 and 429 are added for the question "who writes better code", in that order. The indexes are reused from three slices dropped 20261115, and their dropped entries are removed from the Feature Slices list because `cf check` reports a reused index as a duplicate. What they were:
  - 427 Reviewer Recall, superseded by 430. It planted mutations in real commits and proved each with a test, which measures synthetic defects in a no-tools review and needed a mutation engine. Never implemented. Its design and task file are in `user/archive/`.
  - 428 Design Review Recall and 429 Task Breakdown Review Recall, both superseded by 432. Neither had files.
- The hidden-test requirement is dropped (428).
- 428 and 429 are new work on the replay stack, and 428 runs on project history. The 20261115 rules against both are lifted for these two slices. 429 departs from the architecture's non-goal on public benchmarks. The architecture records all of this as its Amendment (20261129).

**Open for slice design:**
- The producer-only mode's flag name and how it reports the stop (424).
- How the language-adapter seam is shaped beyond Python (421; only Python is implemented).
- How sandbox environment resolution handles projects without a lockfile (421).
- The diff-size rule for the judge (426).
- The rule for when a finding hits a known bug, and how recipes are stored and scored (430).
- The sample count, measured in 425 before any large run.
- What the category filter does with findings outside the behavior categories (437): drop them, as the measurement did, or keep them in the review file where they do not set the verdict and are not sent to the reviser. On the benchmark those categories held 120 of haiku-xhigh's 260 false flags and 5 of its 90 hits. Settled in the 437 design (D6): kept in the review file and the record, out of the findings list.

---

## Future Work
1. [ ] **(1) Additional Language Adapters** — Fairness rule and suite runner for TypeScript (package.json `bin`/`exports`/`main`) and other languages, so non-Python cf projects yield fix cases. Dependencies: [422]. Effort: 3/5.
2. [ ] **(2) OS-Sandboxed Replays** — Run replays under #213's OS sandbox once it lands. Dependencies: [424], #213. Effort: 2/5.
3. [ ] **(3) Concurrent Replays** — Run configs and samples in parallel (#146). Dependencies: [424], #146. Effort: 3/5.
