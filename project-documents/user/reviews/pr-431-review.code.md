---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 431
  url: https://github.com/ecorkran/squadron/pull/431
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/431
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: cc34fd90684409668170bd23f5e7fb7f7462cd2e
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-431-f254d25f/src/squadron/tools/mcp_bridge.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-431-f254d25f/tests/tools/fake_mcp_server.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-431-f254d25f/tests/tools/test_mcp_bridge.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-431-f254d25f/tests/tools/test_cf_contract_live.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-431-f254d25f/src/squadron/tools/cf_tools.py"
  - "/Users/manta/.cache/uv/archive-v0/dDFU8TVqJDelWn2u/mcp/client/session.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-431-f254d25f/CHANGELOG.md"
  - "/Users/manta/.cache/uv/archive-v0/dDFU8TVqJDelWn2u/mcp/shared/exceptions.py"
searches:
  - "grep from mcp|import mcp|isError|inputSchema|mimeType|McpError|MCPProtocolError|FastMCP|outputSchema|structuredContent|serverInfo|protocolVersion|nextCursor|streamablehttp_client|sse_client in ."
  - "grep mcp in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-431-f254d25f/pyproject.toml"
  - "list_files .venv/lib/python*/site-packages/mcp* in ."
  - "grep name = \"mcp(-types)?\"|name = \"mcp\", |name = \"claude-agent-sdk\"|name = \"fastmcp\" in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-431-f254d25f/uv.lock"
  - "list_files **/mcp/client/session.py in /Users/manta/.cache/uv"
  - "list_files **/mcp-*.dist-info/METADATA in /Users/manta/.cache/uv/archive-v0"
  - "grep mcp\\s*(>=|<|==|1\\.|2\\.)|mcp>=|isError|McpError|FastMCP in ."
  - "grep async def call_tool|async def initialize|async def discover|InputRequired|def __init__|async def send_request|_validate_tool_result|async def validate_tool_result in /Users/manta/.cache/uv/archive-v0/dDFU8TVqJDelWn2u/mcp/client/session.py"
  - "grep MCPError|CallToolResult|ServerRequestContext in /Users/manta/.cache/uv/archive-v0/dDFU8TVqJDelWn2u/mcp/__init__.py"
  - "grep class Server\\b|class Server\\(|def __init__|on_call_tool|def run\\( in /Users/manta/.cache/uv/archive-v0/dDFU8TVqJDelWn2u/mcp/server/lowlevel/server.py"
  - "grep CONNECTION_CLOSED|REQUEST_TIMEOUT|class MCPError|def __str__ in /Users/manta/.cache/uv/archive-v0/dDFU8TVqJDelWn2u/mcp/shared"
  - "grep Unknown tool|INVALID_PARAMS in /Users/manta/.cache/uv/archive-v0/dDFU8TVqJDelWn2u/mcp/server/mcpserver"
  - "grep mcp|uv sync|--locked|--frozen|pip install in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-431-f254d25f/.github"
  - "grep mcp in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-431-f254d25f/CHANGELOG.md"
  - "grep class ServerRequestContext|^(LifespanContextT|RequestT|LifespanResultT|RequestParamsT)\\w*\\s*=|ContextT\\w*\\s*=\\s*TypeVar in /Users/manta/.cache/uv/archive-v0/dDFU8TVqJDelWn2u/mcp/server"
  - "grep \\[tool\\.pyright\\] in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-431-f254d25f/pyproject.toml"
  - "grep ^from|^import|CF_MCP|cf_contract|host_cf in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-431-f254d25f/tests/tools/conftest.py"
  - "grep def get_default_environment|def stdio_client|class StdioServerParameters|terminate|process_group|killpg|start_new_session in /Users/manta/.cache/uv/archive-v0/dDFU8TVqJDelWn2u/mcp/client/stdio.py"
  - "grep line-length|\\[tool\\.ruff|select in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-431-f254d25f/pyproject.toml"
turns: 28
promptTokens: 519043
cachedTokens: 469736
cacheWriteTokens: 49287
completionTokens: 7413
durationSeconds: 49.6
costUsd: 0.318952
squadronVersion: 0.26.3
findings:
  - id: F001
    severity: pass
    category: correctness
    summary: "Bridge matches the `mcp` 2.x API"
    location: "src/squadron/tools/mcp_bridge.py:55"
  - id: F002
    severity: pass
    category: test-debt
    summary: "Fake server and tests exercise the real 2.x paths"
    location: "tests/tools/fake_mcp_server.py:95"
  - id: F003
    severity: pass
    category: dependency-config-debt
    summary: "Dependency bound, lockfile and changelog agree"
    location: "pyproject.toml:25"
---

# Review: code — PR #431

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.3190 |

## Findings

### [PASS] Bridge matches the `mcp` 2.x API

- **Result and error names:** `result.is_error` at line 55 and `MCPError`, exported from the `mcp` package, match the cached 2.4.1 sources.
- **Error text:** `MCPError.__str__` returns the message, so the text built at line 117 stays readable.
- **Old names:** a search of the Python files found no remaining `isError`, `inputSchema`, `mimeType` or `McpError`.
- **Fallback import:** removing the 1.x fallback also removes its `pyright: ignore` suppressions.

Reviewer: sonnet-high

### [PASS] Fake server and tests exercise the real 2.x paths

- **Unknown tool:** the fake server now raises `MCPError(INVALID_PARAMS, ...)`. `test_unknown_tool_name` asserts "protocol error" in the result, so it covers the real protocol-error path over a subprocess, not only the monkeypatched one.
- **The original bug:** `test_echo_round_trip` asserts `is_error is False` with the exact content, so reading a wrong attribute name on a successful call would fail it.
- **Handler registration:** the `Server(..., on_list_tools=..., on_call_tool=...)` form matches the 2.4.1 constructor.

Reviewer: sonnet-high

### [PASS] Dependency bound, lockfile and changelog agree

`pyproject.toml` requires `mcp>=2.3,<3`, and `uv.lock` records the same specifier and resolves 2.4.1. `CHANGELOG.md` states both that 1.x support is dropped and that the tool-call bug (#74) is fixed.

Reviewer: sonnet-high

### Run Digest

- Response length: 1706 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 28
- Tokens — prompt / cached / cache write / completion / reasoning: 519043 / 469736 / 49287 / 7413 / not computed
- Duration: 49.6 s
- Cost: $0.32
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
