## Recipe

Recipe `ember-deepseek`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 10 findings | $0.0616 |
| review deepseek4-flash | review | deepseek4-flash | deepseek/deepseek-v4.1-flash-1214 | ok | 11 findings | $0.0277 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 10 → 8 findings | $0.0023 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| muse-ember | performance-resource | CONCERN | src/manta_trading/data/acquisition/daemon/minute.py:302 | Unbounded universe scan and per-chunk query added to every minute cycle, unmeasured |
| deepseek4-flash | dependency-config-debt | CONCERN | deploy/sudoers.d/manta-ops:1-5 | The sudoers file omits the repair interpreter the cutover runs under sudo |
| deepseek4-flash | documentation-drift | CONCERN | deploy/systemd/mt-minute-pass.timer:2-7 | `mt-minute-pass.timer` still advertises a 30-minute stagger it no longer has |
| deepseek4-flash | performance-resource | CONCERN | src/manta_trading/data/acquisition/daemon/minute.py\#_do_minute_symbol | A pool connection and a query per chunk, even when the response carried no bars |
| deepseek4-flash | test-debt | CONCERN | test/unit/test_cutover_921.py:41-60 | The no-side-effects fixture patches process-global `subprocess.run` and `time.sleep` |
