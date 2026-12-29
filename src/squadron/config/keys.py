"""Typed config key definitions and defaults for persistent configuration."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ConfigKey:
    """Definition of a persistent configuration key."""

    name: str
    type_: type
    default: object
    description: str


# Keys read through squadron.config.manager.get_positive_int_config (slice 174 D1).
FOREGROUND_IDLE_TIMEOUT_KEY = "pipeline.foreground_idle_timeout_s"
RUN_HEARTBEAT_INTERVAL_KEY = "pipeline.run_heartbeat_interval_s"
CF_CLI_TIMEOUT_KEY = "cf.cli_timeout_s"
# Slice 204 D3: a project's own lint, type and test commands. The list is read with
# squadron.config.manager.read_check_commands, never from the merged config: only the
# project's committed file may set it.
CHECKS_COMMANDS_KEY = "checks.commands"
CHECKS_TIMEOUT_KEY = "checks.timeout_s"
CODEX_PERSIST_THREADS_KEY = "codex.persist_threads"
BENCHMARK_AUTH_PROBE_TIMEOUT_KEY = "benchmark.auth_probe_timeout_s"
BENCHMARK_INSTALL_TIMEOUT_KEY = "benchmark.install_timeout_s"
BENCHMARK_SUITE_TIMEOUT_KEY = "benchmark.suite_timeout_s"
# Slice 429 D9: the public-case image pull and the dataset row export.
BENCHMARK_PUBLIC_PULL_TIMEOUT_KEY = "benchmark.public_pull_timeout_s"
# Slice 434 D3, D5: a recipe review stage still running after this many seconds logs one
# WARNING naming it; the call is not stopped. Read with get_positive_int_config.
REVIEW_RECIPE_STAGE_SLOW_KEY = "review.recipe_stage_slow_s"
# #354: wall-clock cap on one review provider call (each turn); past it the call ends as
# ProviderTimeoutError. Read with get_positive_int_config.
REVIEW_CALL_TIMEOUT_KEY = "review.call_timeout_s"
BENCHMARK_PLANNED_SAMPLES_KEY = "benchmark.planned_samples"
# Slice 425 D7, D8: the benchmark grading review. The first two have no default and
# read as unset (None) until configured; `grade` refuses naming each one.
BENCHMARK_GRADING_REVIEW_MODEL_KEY = "benchmark.grading_review_model"
BENCHMARK_REVIEW_TIMEOUT_KEY = "benchmark.review_timeout_s"
# Read by `sq benchmark grade` through GradeServices.read_config (get_config for the repo),
# then held to REVIEW_FLOOR_RUNS_MINIMUM by benchmark.grading_config.check_review_floor_runs.
BENCHMARK_REVIEW_FLOOR_RUNS_KEY = "benchmark.review_floor_runs"
# A noise floor is a min and a max over runs, so it needs at least two.
REVIEW_FLOOR_RUNS_MINIMUM = 2
# Slice 426 D12, D14: the slice-case diff judge. The alias has no default and reads as
# unset (None) until configured; `judge` refuses naming it. The limit is read through
# get_positive_int_config.
BENCHMARK_JUDGE_MODEL_KEY = "benchmark.judge_model"
# Slice 430 D1, D7: the bound on recall's local-repo git calls (read through
# get_positive_int_config).
BENCHMARK_RECALL_FETCH_TIMEOUT_KEY = "benchmark.recall_fetch_timeout_s"
BENCHMARK_JUDGE_MAX_PROMPT_CHARS_KEY = "benchmark.judge_max_prompt_chars"
METROLOGY_JUDGE_TIMEOUT_KEY = "metrology.judge_timeout_s"
# Read by pipeline.run_spend.read_cost_cap (slice 947 D3); unset means no cap.
COST_CAP_KEY = "pipeline.max_cost_usd"
# Read by pipeline.convergence.read_document_max_lines (slice 952 D7); unset means no
# split advice.
DOCUMENT_MAX_LINES_KEY = "pipeline.document_max_lines"
# Read by pipeline.pause_hook.start_pause_command (#302); unset means no command.
ON_PAUSE_COMMAND_KEY = "pipeline.on_pause_command"
# Read by pipeline.pause_hook.command_takes_pause (#451); a comma-separated list.
ON_PAUSE_KINDS_KEY = "pipeline.on_pause_kinds"
# Slice 951 D5: the summary template a rotation renders; read with get_typed_config.
COMPACT_TEMPLATE_KEY = "compact.template"
COMPACT_INSTRUCTIONS_KEY = "compact.instructions"
# Slice 951 D2, D9: the dispatch context lines, read by pipeline.context_ceiling.ContextLimits.
# The two token keys go through get_positive_int_config, the share through
# get_open_unit_interval_config.
CONTEXT_ROTATE_TOKENS_KEY = "pipeline.context_rotate_tokens"
CONTEXT_CEILING_TOKENS_KEY = "pipeline.context_ceiling_tokens"
CONTEXT_WARN_SHARE_KEY = "pipeline.context_warn_share"
# Read by pipeline.emit.clipboard_enabled and `sq _summary-instructions --clipboard` (#380).
SUMMARY_CLIPBOARD_KEY = "summary.clipboard"

CONFIG_KEYS: dict[str, ConfigKey] = {
    "cwd": ConfigKey(
        name="cwd",
        type_=str,
        default=".",
        description="Default working directory for review commands",
    ),
    "verbosity": ConfigKey(
        name="verbosity",
        type_=int,
        default=0,
        description="Default verbosity (0=summary, 1=findings, 2=tool details)",
    ),
    "default_rules": ConfigKey(
        name="default_rules",
        type_=str,
        default=None,
        description="Default rules file path for code reviews",
    ),
    "default_review_profile": ConfigKey(
        name="default_review_profile",
        type_=str,
        default=None,
        description=("Default provider profile for review commands (e.g. openrouter, sdk)"),
    ),
    "default_model": ConfigKey(
        name="default_model",
        type_=str,
        default=None,
        description="Default model for 'review slice', 'tasks' and 'arch' (e.g. opus, sonnet)",
    ),
    "default_model_arch": ConfigKey(
        name="default_model_arch",
        type_=str,
        default=None,
        description="Default model for 'review arch' (overrides default_model)",
    ),
    "default_model_slice": ConfigKey(
        name="default_model_slice",
        type_=str,
        default=None,
        description="Default model for 'review slice' (overrides default_model)",
    ),
    "default_model_tasks": ConfigKey(
        name="default_model_tasks",
        type_=str,
        default=None,
        description="Default model for 'review tasks' (overrides default_model)",
    ),
    "rules_dir": ConfigKey(
        name="rules_dir",
        type_=str,
        default=None,
        description="Default rules directory for auto-detected language rules",
    ),
    COMPACT_TEMPLATE_KEY: ConfigKey(
        name=COMPACT_TEMPLATE_KEY,
        type_=str,
        default="minimal",
        description=(
            "Compaction template name for summary and compaction commands. "
            "Resolved against ~/.config/squadron/compaction/ then "
            "src/squadron/data/compaction/."
        ),
    ),
    COMPACT_INSTRUCTIONS_KEY: ConfigKey(
        name=COMPACT_INSTRUCTIONS_KEY,
        type_=str,
        default=None,
        description=(
            "Literal compaction instructions for summary and compaction commands. "
            "If set, overrides compact.template. Param substitution still applies."
        ),
    ),
    SUMMARY_CLIPBOARD_KEY: ConfigKey(
        name=SUMMARY_CLIPBOARD_KEY,
        type_=bool,
        default=False,
        description=(
            "Copy summaries to the system clipboard: the built-in pipelines' summary "
            "steps (their `clipboard-optional` emit) and `/sq:summary`. Off by default; "
            "a `clipboard` emit in your own pipeline copies either way."
        ),
    ),
    "pipeline.auto_memory": ConfigKey(
        name="pipeline.auto_memory",
        type_=bool,
        default=True,
        description=(
            "Load (and let the agent write) Claude Code's per-project auto-memory "
            "in pipeline sessions and pipeline dispatch only. Reviews, judges, "
            "PR, summary, and audit paths always run with memory off."
        ),
    ),
    "pipeline.user_settings": ConfigKey(
        name="pipeline.user_settings",
        type_=bool,
        default=False,
        description=(
            "Also load your user CLAUDE.md and user settings (output style included) in "
            "pipeline sessions and pipeline dispatch. Off by default so a run behaves the "
            "same whoever starts it. Reviews always load project settings only."
        ),
    ),
    "pipeline.claude_settings": ConfigKey(
        name="pipeline.claude_settings",
        type_=str,
        default="",
        description=(
            "Claude Code settings as inline JSON, passed like `claude --settings` to "
            "pipeline sessions and pipeline dispatch on SDK models. Empty passes none. "
            "Benchmark sandboxes set it to confine the producer to its sandbox."
        ),
    ),
    "pipeline.background_idle_timeout_s": ConfigKey(
        name="pipeline.background_idle_timeout_s",
        type_=int,
        default=1800,
        description=(
            "Seconds of silence a pipeline dispatch tolerates while waiting for "
            "background agents and shells it started. Shells send no progress, so a "
            "shell that runs longer than this is stopped. After that, they are stopped "
            "and the dispatch returns what it has. Foreground turns use "
            "pipeline.foreground_idle_timeout_s."
        ),
    ),
    "pipeline.git_write_timeout_s": ConfigKey(
        name="pipeline.git_write_timeout_s",
        type_=int,
        default=600,
        description=(
            "Seconds a pipeline commit or merge may take, the repository's hooks "
            "included. Other git calls are bounded at 30 seconds."
        ),
    ),
    ON_PAUSE_COMMAND_KEY: ConfigKey(
        name=ON_PAUSE_COMMAND_KEY,
        type_=str,
        default=None,
        description=(
            "Command started when an `sq run` ends paused, for any checkpoint kind; it "
            "receives the run id as its last argument and runs in the run's directory. "
            "Started detached after run state is saved and the run lock is released, so it "
            "may resume the run at once. `sq run` never waits for it; if it cannot start, "
            "one warning is logged and the run is unchanged. Split like a shell line but "
            "run without a shell. Skip it for one run with --no-pause-hook. Unset means none. "
            "pipeline.on_pause_kinds says which pauses are left to it."
        ),
    ),
    ON_PAUSE_KINDS_KEY: ConfigKey(
        name=ON_PAUSE_KINDS_KEY,
        type_=str,
        default="agent_question",
        description=(
            "Checkpoint kinds that pipeline.on_pause_command answers, comma-separated "
            "(for example agent_question,awaits_human). A pause of a listed kind has "
            "checkpoint.has_pause_command true: the command acts and nobody else does. For "
            "any other kind it is false, and the command must not act. The command starts "
            "on every pause. Empty means it answers none."
        ),
    ),
    COST_CAP_KEY: ConfigKey(
        name=COST_CAP_KEY,
        type_=float,
        default=None,
        description=(
            "Dollar cap on one `sq run` invocation's known LLM spend. Unset means no cap. "
            "Best-effort: the run fails at the action that crosses the cap, so it can "
            "overshoot by the cost of the actions in flight (one action, or one per branch "
            "of a fan_out step). A resumed run counts from $0. Actions that report no cost "
            "are not counted; an action whose usage record is unreadable fails the run, "
            "since the tally can't be trusted. Must be positive."
        ),
    ),
    DOCUMENT_MAX_LINES_KEY: ConfigKey(
        name=DOCUMENT_MAX_LINES_KEY,
        type_=int,
        default=None,
        description=(
            "Lines a reviewed document may have before a loop that paused as "
            "not_converging advises splitting it. Body lines are counted, without the "
            "frontmatter. Unset means no split advice. Must be positive."
        ),
    ),
    CONTEXT_ROTATE_TOKENS_KEY: ConfigKey(
        name=CONTEXT_ROTATE_TOKENS_KEY,
        type_=int,
        default=200_000,
        description=(
            "Context tokens past which a pipeline dispatch's session rotates at the "
            "agent's next commit: the session is summarised and the step continues in a "
            "fresh one. Must be positive and no higher than pipeline.context_ceiling_tokens."
        ),
    ),
    CONTEXT_CEILING_TOKENS_KEY: ConfigKey(
        name=CONTEXT_CEILING_TOKENS_KEY,
        type_=int,
        default=500_000,
        description=(
            "Context tokens at which a pipeline dispatch's session rotates at its next "
            "tool call, commit or not, so the window never fills. Must be positive."
        ),
    ),
    CONTEXT_WARN_SHARE_KEY: ConfigKey(
        name=CONTEXT_WARN_SHARE_KEY,
        type_=float,
        default=0.8,
        description=(
            "Share of the model's context window past which a pipeline dispatch logs one "
            "warning per connection. Must be greater than 0 and less than 1."
        ),
    ),
    FOREGROUND_IDLE_TIMEOUT_KEY: ConfigKey(
        name=FOREGROUND_IDLE_TIMEOUT_KEY,
        type_=int,
        default=1800,
        description=(
            "Seconds of silence a pipeline dispatch tolerates on a foreground turn. "
            "After that, the turn is interrupted and the step fails as stalled. "
            "Silence, not total time; must be positive."
        ),
    ),
    RUN_HEARTBEAT_INTERVAL_KEY: ConfigKey(
        name=RUN_HEARTBEAT_INTERVAL_KEY,
        type_=int,
        default=30,
        description=(
            "Seconds between a running pipeline's heartbeat writes to its run state. "
            "A run is listed as stale after ten missed intervals; must be positive."
        ),
    ),
    REVIEW_CALL_TIMEOUT_KEY: ConfigKey(
        name=REVIEW_CALL_TIMEOUT_KEY,
        type_=int,
        default=3600,
        description=(
            "Wall-clock cap in seconds on one review provider call (each turn, recovery "
            "turn included). A call still running then is stopped and the review fails "
            "with a timeout error. Agentic reviews are legitimately slow, so keep it "
            "generous; must be positive."
        ),
    ),
    REVIEW_RECIPE_STAGE_SLOW_KEY: ConfigKey(
        name=REVIEW_RECIPE_STAGE_SLOW_KEY,
        type_=int,
        default=1800,
        description=(
            "Seconds after which a recipe review stage still running logs one slow-stage "
            "WARNING naming the recipe, stage and alias. The call is not stopped; must "
            "be positive."
        ),
    ),
    "review.max_file_size_bytes": ConfigKey(
        name="review.max_file_size_bytes",
        type_=int,
        default=100_000,
        description=(
            "Per-file injection cap (bytes) for providers that can't read files "
            "directly. Content beyond this is truncated with a marker."
        ),
    ),
    "review.inject_conventions": ConfigKey(
        name="review.inject_conventions",
        type_=bool,
        default=False,
        description=(
            "Put the project's conventions file (AGENTS.md, else CLAUDE.md) whole into "
            "every review prompt. Off by default: reviewers get the rule files marked "
            "`steps: [review]` (the guide's and the project's) instead."
        ),
    ),
    "review.max_total_injection_bytes": ConfigKey(
        name="review.max_total_injection_bytes",
        type_=int,
        default=500_000,
        description=(
            "Total injection cap (bytes) across all files/diff content for "
            "providers that can't read files directly."
        ),
    ),
    "review.max_unseen_diff_fraction": ConfigKey(
        name="review.max_unseen_diff_fraction",
        type_=float,
        default=0.5,
        description=(
            "A code review PASS is capped at CONCERNS when more than this fraction "
            "(0 to 1) of the diff never reached the model, whatever tool calls it made."
        ),
    ),
    "review.large_diff_chars": ConfigKey(
        name="review.large_diff_chars",
        type_=int,
        default=100_000,
        description=(
            "Diff size (characters) from which a code review PASS needs at least "
            "review.min_tool_calls_large_diff successful tool calls, if tools were offered."
        ),
    ),
    "review.min_tool_calls_large_diff": ConfigKey(
        name="review.min_tool_calls_large_diff",
        type_=int,
        default=3,
        description=(
            "Successful tool calls a code review PASS needs on a diff of "
            "review.large_diff_chars or more; fewer caps the PASS at CONCERNS."
        ),
    ),
    "project_rules.max_chars": ConfigKey(
        name="project_rules.max_chars",
        type_=int,
        default=48_000,
        description=(
            "Character budget for the conventions file plus rule files injected into "
            "non-SDK dispatches. Rules that don't fit are dropped with a warning; a "
            "conventions file alone over the budget fails the dispatch."
        ),
    ),
    "metrology.store_dir": ConfigKey(
        name="metrology.store_dir",
        type_=str,
        default=None,
        description=(
            "Metrology store location override (defaults to "
            "~/.config/squadron/metrology/). Mainly for tests."
        ),
    ),
    "review.external_reviews_dir": ConfigKey(
        name="review.external_reviews_dir",
        type_=str,
        default=None,
        description=(
            "Where reviews land for a repository that has no "
            "project-documents/ of its own — a PR review in someone else's "
            "checkout. Unset, such reviews go to "
            "~/.config/squadron/reviews/<host>/<owner>/<repo>/. A repository "
            "that does have a reviews directory keeps its reviews there, and "
            "--reviews-dir overrides both."
        ),
    ),
    "metrology.sample_budget": ConfigKey(
        name="metrology.sample_budget",
        type_=int,
        default=20,
        description=(
            "Per-project ceiling on human sample verdicts the capture "
            "surface will write. At or above this count, capture reports the "
            "ceiling and records nothing (a normal outcome, not an error)."
        ),
    ),
    "metrology.project_id": ConfigKey(
        name="metrology.project_id",
        type_=str,
        default=None,
        description=(
            "Recorded fallback project identity for repos with no git remote "
            "(project-level, via .squadron.toml). Never a filesystem path."
        ),
    ),
    "metrology.max_file_lines": ConfigKey(
        name="metrology.max_file_lines",
        type_=int,
        default=None,
        description=(
            "Project-declared maximum non-blank lines per file, checked by "
            "'sq metrology snapshot'. Unset means no limit is declared; squadron "
            "applies no default."
        ),
    ),
    "metrology.max_function_lines": ConfigKey(
        name="metrology.max_function_lines",
        type_=int,
        default=None,
        description=(
            "Project-declared maximum non-blank lines per function, checked by "
            "'sq metrology snapshot'. Unset means no limit is declared."
        ),
    ),
    "metrology.snapshot_exclude": ConfigKey(
        name="metrology.snapshot_exclude",
        type_=str,
        default=None,
        description=(
            "Comma-separated glob patterns excluded from 'sq metrology snapshot' "
            "(for example vendored or generated code). Applied through git "
            "pathspecs to every metric alike."
        ),
    ),
    "metrology.coverage_report": ConfigKey(
        name="metrology.coverage_report",
        type_=str,
        default=None,
        description=(
            "Repo-relative path to a Cobertura XML coverage report that "
            "'sq metrology snapshot' reads for covered and coverable lines. The report "
            "must be gitignored and newer than every tracked file. Unset means "
            "coverage is not configured."
        ),
    ),
    "metrology.snapshot_tool_timeout_s": ConfigKey(
        name="metrology.snapshot_tool_timeout_s",
        type_=int,
        default=600,
        description=(
            "Timeout in seconds for each tool subprocess call made by "
            "'sq metrology snapshot' (version probes, uv check, each file chunk)."
        ),
    ),
    "metrology.min_evidence_n": ConfigKey(
        name="metrology.min_evidence_n",
        type_=int,
        default=5,
        description=(
            "Minimum-evidence floor for metrology reports: a report cell "
            "with n below this is marked below_floor. Reported by 321, "
            "consumed by 322 to gate recommendations."
        ),
    ),
    "metrology.trend_bucket": ConfigKey(
        name="metrology.trend_bucket",
        type_=str,
        default="month",
        description=("Default time-bucket grain for 'sq metrology report trend' (--bucket overrides)."),
    ),
    "metrology.graduate_match_rate": ConfigKey(
        name="metrology.graduate_match_rate",
        type_=float,
        default=0.9,
        description=(
            "Agreement at or above which, and at or above metrology.min_evidence_n, "
            "a (template, model) pairing is recommended for GRADUATE."
        ),
    ),
    "metrology.tighten_match_rate": ConfigKey(
        name="metrology.tighten_match_rate",
        type_=float,
        default=0.6,
        description=(
            "Agreement at or below which a TIGHTEN warning is emitted, "
            "regardless of evidence volume (not floor-gated)."
        ),
    ),
    "metrology.residual_sample_rate": ConfigKey(
        name="metrology.residual_sample_rate",
        type_=float,
        default=0.1,
        description=(
            "Fraction of a graduated config's unsampled judge results offered "
            "for continued residual spot-checking via 'sq metrology offers'."
        ),
    ),
    "metrology.audit_variance_runs": ConfigKey(
        name="metrology.audit_variance_runs",
        type_=int,
        default=3,
        description=(
            "Runs per project in an audit variance series. Three observes a "
            "spread without claiming statistical rigor; raise it to buy "
            "confidence in the measured noise floor."
        ),
    ),
    "metrology.audit_timeout_s": ConfigKey(
        name="metrology.audit_timeout_s",
        type_=int,
        default=3600,
        description=(
            "Wall-clock cap per audit run, in seconds. Bounds pathology (a "
            "hung or stalled agent stream); it does not pace normal runs, "
            "which on a large fanned-out repo are legitimately slow."
        ),
    ),
    METROLOGY_JUDGE_TIMEOUT_KEY: ConfigKey(
        name=METROLOGY_JUDGE_TIMEOUT_KEY,
        type_=int,
        default=600,
        description=(
            "Wall-clock cap per pairwise judge call in `sq replay judge`, in seconds. "
            "A call that exceeds it is cancelled and handled as one that raised."
        ),
    ),
    "metrology.audit_rate_limit_retries": ConfigKey(
        name="metrology.audit_rate_limit_retries",
        type_=int,
        default=10,
        description=(
            "How many times a rate-limited audit retries before giving up. "
            "Ten was exactly sufficient on a small repo, so larger repos with "
            "subagent fan-out may need more."
        ),
    ),
    "metrology.audit_rate_limit_cap_s": ConfigKey(
        name="metrology.audit_rate_limit_cap_s",
        type_=int,
        default=60,
        description=(
            "Ceiling on the exponential rate-limit backoff, in seconds. The "
            "delay doubles per attempt until it reaches this value."
        ),
    ),
    "metrology.audit_run_cooldown_s": ConfigKey(
        name="metrology.audit_run_cooldown_s",
        type_=int,
        default=60,
        description=(
            "Pause between runs in a variance series, in seconds. Lowers the "
            "request rate a campaign presents rather than absorbing throttles "
            "after the fact. Not applied before the first run or after the last."
        ),
    ),
    "metrology.audit_profile": ConfigKey(
        name="metrology.audit_profile",
        type_=str,
        default=None,
        description=("Provider profile for audit runs. Unset falls back to the review default."),
    ),
    "metrology.audit_model": ConfigKey(
        name="metrology.audit_model",
        type_=str,
        default=None,
        description=(
            "Model for audit runs. Unset sends no --model, so the CLI picks "
            "its own default — measured as a 1M-context Opus, the most "
            "expensive option available. Pin it: an unpinned model is not a "
            "fixed instrument, so a floor measured today is not comparable "
            "to one measured after that default shifts."
        ),
    ),
    "metrology.preemption_fragment_dir": ConfigKey(
        name="metrology.preemption_fragment_dir",
        type_=str,
        default="~/.config/squadron/metrology/preemption",
        description=(
            "Directory 'sq metrology preempt generate' writes pre-emption "
            "fragment files into, one per project. A pipeline opts into a "
            "fragment by naming its path explicitly, so moving this only "
            "affects where generation writes — never what dispatch reads."
        ),
    ),
    "events.timeout_seconds": ConfigKey(
        name="events.timeout_seconds",
        type_=int,
        default=30,
        description=(
            "Per-action timeout (seconds) for event action execution. "
            "Exceeding it is treated as a Fail, attributed to the action."
        ),
    ),
    "agent.confine_signals": ConfigKey(
        name="agent.confine_signals",
        type_=bool,
        default=True,
        description=(
            "Let a Claude agent that squadron starts stop only processes it started itself. "
            "Enforced by the kernel on macOS and on Linux 6.12 or later. Turn it off for a "
            "project whose build needs sudo or, on macOS, starts a sandbox of its own "
            "(`swift build`, for one)."
        ),
    ),
    "agent.max_tool_iterations": ConfigKey(
        name="agent.max_tool_iterations",
        type_=int,
        default=20,
        description=(
            "Max agentic-loop turns for OpenAI-compatible agents before the "
            "max-iterations guard fires a ProviderError."
        ),
    ),
    "agent.max_history_chars": ConfigKey(
        name="agent.max_history_chars",
        type_=int,
        default=1_000_000,
        description=(
            "Accumulated message-history size (characters) that triggers the "
            "agentic loop's history-budget guard for OpenAI-compatible agents."
        ),
    ),
    "agent.max_tool_result_chars": ConfigKey(
        name="agent.max_tool_result_chars",
        type_=int,
        default=384_000,
        description=(
            "Max characters of a single tool result admitted into agent history. "
            "Must stay above what a tool can itself return (tools/limits.py: "
            "MAX_READ_BYTES 256_000, MAX_OUTPUT_BYTES 64_000) — a lower value "
            "re-truncates results the tool already truncated correctly, replacing "
            "its own marker with a cut mid-line."
        ),
    ),
    "cf.mcp_command": ConfigKey(
        name="cf.mcp_command",
        type_=str,
        default="npx -y @context-forge/mcp",
        description=(
            "Launch command for the context-forge MCP stdio server, split with "
            "shlex.split. Override for local-dev builds or to pin a version."
        ),
    ),
    "cf.mcp_timeout_s": ConfigKey(
        name="cf.mcp_timeout_s",
        type_=int,
        default=60,
        description=(
            "Wall-clock cap in seconds per context-forge MCP bridge call, "
            "covering spawn, initialize, and the tool call together."
        ),
    ),
    CF_CLI_TIMEOUT_KEY: ConfigKey(
        name=CF_CLI_TIMEOUT_KEY,
        type_=int,
        default=300,
        description=(
            "Wall-clock cap in seconds on each cf CLI call made by sq onboard "
            "(detect, init, project list, config set, prompt get). A call that "
            "exceeds it fails with an error naming the command."
        ),
    ),
    BENCHMARK_AUTH_PROBE_TIMEOUT_KEY: ConfigKey(
        name=BENCHMARK_AUTH_PROBE_TIMEOUT_KEY,
        type_=int,
        default=120,
        description=(
            "Wall-clock cap in seconds on each sq benchmark auth-check probe "
            "(one model call in a scrubbed environment). A probe that exceeds "
            "it is recorded as a no with reason 'timed out'."
        ),
    ),
    BENCHMARK_INSTALL_TIMEOUT_KEY: ConfigKey(
        name=BENCHMARK_INSTALL_TIMEOUT_KEY,
        type_=int,
        default=900,
        description=(
            "Wall-clock cap in seconds on installing a benchmark sandbox's "
            "dependencies from its lockfile (uv sync --locked). Exceeding it fails "
            "environment resolution with reason install_timeout."
        ),
    ),
    BENCHMARK_SUITE_TIMEOUT_KEY: ConfigKey(
        name=BENCHMARK_SUITE_TIMEOUT_KEY,
        type_=int,
        default=1800,
        description=(
            "Wall-clock cap in seconds on one benchmark suite run (pytest in the "
            "sandbox). A run that exceeds it returns the results reported so far, "
            "with every unreported node marked not_run."
        ),
    ),
    BENCHMARK_PUBLIC_PULL_TIMEOUT_KEY: ConfigKey(
        name=BENCHMARK_PUBLIC_PULL_TIMEOUT_KEY,
        type_=int,
        default=3600,
        description=(
            "Wall-clock cap in seconds on each public-case image pull and on the "
            "dataset row export. A pull or export that exceeds it fails naming the "
            "image or the dataset."
        ),
    ),
    BENCHMARK_PLANNED_SAMPLES_KEY: ConfigKey(
        name=BENCHMARK_PLANNED_SAMPLES_KEY,
        type_=int,
        default=3,
        description=(
            "Samples per case (k) the benchmark plans to run per config; "
            "'sq benchmark run' uses it when --samples is not given."
        ),
    ),
    BENCHMARK_GRADING_REVIEW_MODEL_KEY: ConfigKey(
        name=BENCHMARK_GRADING_REVIEW_MODEL_KEY,
        type_=str,
        default=None,
        description=(
            "Model alias for the fixed code review that 'sq benchmark grade' runs on "
            "every graded diff. No default: grading refuses until an alias is set "
            "here or passed as --review-model."
        ),
    ),
    BENCHMARK_REVIEW_TIMEOUT_KEY: ConfigKey(
        name=BENCHMARK_REVIEW_TIMEOUT_KEY,
        type_=float,
        default=None,
        description=(
            "Wall-clock cap in seconds, a positive number, on one grading review "
            "call. No default: grading refuses until it is set."
        ),
    ),
    BENCHMARK_RECALL_FETCH_TIMEOUT_KEY: ConfigKey(
        name=BENCHMARK_RECALL_FETCH_TIMEOUT_KEY,
        type_=int,
        default=120,
        description=(
            "Wall-clock cap in seconds on each local-repo git call of sq benchmark "
            "recall: the git show that derives bug locations at cases add, and the "
            "rev-list, fetch and rev-parse that give the review sandbox its ancestry "
            "back to base. Independent of the sandbox's own fixed bound."
        ),
    ),
    BENCHMARK_REVIEW_FLOOR_RUNS_KEY: ConfigKey(
        name=BENCHMARK_REVIEW_FLOOR_RUNS_KEY,
        type_=int,
        default=3,
        description=(
            "How many times each case's reference diff is reviewed to measure the "
            "grading review's noise floor. At least 2: a floor never comes from "
            "fewer runs."
        ),
    ),
    BENCHMARK_JUDGE_MODEL_KEY: ConfigKey(
        name=BENCHMARK_JUDGE_MODEL_KEY,
        type_=str,
        default=None,
        description=(
            "Model alias for the pairwise judge that 'sq benchmark judge' runs over "
            "slice-case diffs. No default: judging refuses until an alias is set "
            "here or passed as --judge-model."
        ),
    ),
    BENCHMARK_JUDGE_MAX_PROMPT_CHARS_KEY: ConfigKey(
        name=BENCHMARK_JUDGE_MAX_PROMPT_CHARS_KEY,
        type_=int,
        default=400000,
        description=(
            "Largest judge prompt, in characters (about 100k tokens at four per token), "
            "'sq benchmark judge' will send. A slice case whose longest pair prompt is "
            "over it is not judged and is counted as over size; nothing is truncated."
        ),
    ),
    CHECKS_COMMANDS_KEY: ConfigKey(
        name=CHECKS_COMMANDS_KEY,
        type_=list,
        default=None,
        description=(
            "The commands that must pass before a slice is merged (lint, types, tests), as "
            "a list in the project's committed .squadron.toml. Edit the file; "
            "'sq config set' cannot write a list."
        ),
    ),
    CHECKS_TIMEOUT_KEY: ConfigKey(
        name=CHECKS_TIMEOUT_KEY,
        type_=int,
        default=1800,
        description=(
            "Wall-clock cap in seconds on each command of checks.commands. A command "
            "that reaches it is stopped and counts as failed."
        ),
    ),
    "codex.turn_timeout_s": ConfigKey(
        name="codex.turn_timeout_s",
        type_=int,
        default=1800,
        description=(
            "Wall-clock cap in seconds on one Codex turn (thread.run). Bounds a hung "
            "runtime; agentic reviews are legitimately slow, so keep it generous."
        ),
    ),
    "codex.login_timeout_s": ConfigKey(
        name="codex.login_timeout_s",
        type_=int,
        default=300,
        description=(
            "Wall-clock cap in seconds on waiting for browser or device-code login "
            "in 'sq auth login'. Overridden by --timeout."
        ),
    ),
    "codex.account_timeout_s": ConfigKey(
        name="codex.account_timeout_s",
        type_=int,
        default=30,
        description=(
            "Wall-clock cap in seconds on short Codex runtime calls: runtime start "
            "plus the account lookup (sq auth status, post-login) or logout "
            "(sq auth logout), and interrupting a timed-out turn."
        ),
    ),
    CODEX_PERSIST_THREADS_KEY: ConfigKey(
        name=CODEX_PERSIST_THREADS_KEY,
        type_=bool,
        default=False,
        description=(
            "Save each Codex thread squadron starts under ~/.codex/sessions. Off, a "
            "thread leaves no session file and no entry in the Codex or ChatGPT "
            "desktop sidebar. Benchmark sandboxes turn it on for the leak scan."
        ),
    ),
}


def get_default(key: str) -> object:
    """Return the default value for a config key.

    Raises KeyError if the key is not defined.
    """
    if key not in CONFIG_KEYS:
        raise KeyError(f"Unknown config key: {key}")
    return CONFIG_KEYS[key].default
