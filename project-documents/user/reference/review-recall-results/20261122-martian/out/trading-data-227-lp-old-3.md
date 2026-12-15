## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.5689 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0167 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 7 → 6 findings | $0.0017 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | dependency-config-debt | CONCERN | pyproject.toml:72-75 | The configured type checker does not cover the new Python |
| haiku | documentation-drift | CONCERN | scripts/cutover_227_tick_backup.py | Module docstring says thirteen steps, but the step table has twelve |
