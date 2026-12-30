---
docType: reference
project: squadron
dateCreated: 20261223
dateUpdated: 20261223
status: complete
---

# Claude Opus 5.6 and Sonnet 5.6 (2026-12-22)

Results: section 24 of [../RESULTS.md](../RESULTS.md). File labels name the model: `opus56-high`, `sonnet56-high`, `opus55-high`, `sonnet55-high`, `haiku55-xhigh`, then the run number.

- `batch.sh`, `batch2.sh`, `batch3.sh`: the reviews, with `run_doc.sh` for one document review (outputs in `out/`). The code reviews are in `../20261122-martian/out/`. The second claude-haiku-5-5 (xhigh) run used `run_doc.sh` directly.
- `judge.sh`: judges code review entries through `../20261122-martian/judge_sdk_proxy.py`; score with `../20261122-martian/e14.py`.
- `prepare_grade.py`, `grade.py`, `score.py`: blind document grades in `grade/`, keyed by `map.json`. `prepare_grade2.py`, `grade2/` and `map2.json` are the second pile: `score.py grade2 "" map2.json`.
- `writers.sh`, `judge_writers.sh`, `writers-report-2026-12-23.txt`: the writer replays. The replay records are not in the repository: `~/.config/squadron/models56-20261222/metrology` (`metrology.before-outcome-fix` beside it is the copy from before 22 outcomes were corrected).
- `.env` and a `.squadron.toml` with its own `metrology.store_dir` are needed in the checkout that runs these.
