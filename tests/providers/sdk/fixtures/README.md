---
docType: test-fixture
project: squadron
slice: usage-and-cost-tracking
dateCreated: 20261014
dateUpdated: 20261014
---

# SDK result fixtures

`result_message_real.json` is the JSON result object from one real Claude CLI call. The SDK parses that object into `ResultMessage`, passing `usage` through unchanged.

- Capture command: `claude -p --output-format json "Reply with the word ok."`
- `claude` CLI: 2.1.296
- `claude-agent-sdk`: 0.2.162 (the pinned version)

Sanitizing: `result` was replaced with `"ok"` and `session_id` with a placeholder. Only the fields `ResultMessage` declares were kept: `subtype`, `duration_ms`, `duration_api_ms`, `is_error`, `num_turns`, `stop_reason`, `total_cost_usd`, `usage`, `session_id`, `result`. `usage` is exactly as emitted.

# Recorded `/code-review` streams

`command_<name>.jsonl` holds every message Claude Code sent for one run of `/code-review` through the Agent SDK, one JSON object a line, with the options a command review uses. `command_stream_version.json` holds the Claude Code version they came from; `test_command_stream_version.py` fails when the installed SDK runs another one.

To record them again (live calls on the Claude login, claude-sonnet-5-6, in a scratch repository):

```bash
uv run python -m tests.providers.sdk.fixtures.record_command_streams /tmp/command-streams
```

The raw messages go to the directory named; never commit them. Name streams after it to record only those.

| Stream | How it came about |
|---|---|
| `good` | live: a diff with two planted bugs |
| `diff_not_read` | live: a range whose base does not exist |
| `top_level` | live: a command name that does not exist, so the session's own model answers |
| `login_failure` | live: an empty `CLAUDE_CONFIG_DIR` and no login variables |
| `no_answer` | **edited**: `good` without the `StructuredOutput` call and its result. No live run could be made to end without an answer |

Sanitizing, done by the recorder: ids are numbered placeholders, one for each distinct id; paths, rate-limit values and thinking signatures are placeholders; the command's own prompt is replaced; `init`, `user`, `assistant` and `result` messages keep only the fields the recorder lists. After recording, search the files for your home directory, user name and email.
