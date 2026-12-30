#!/usr/bin/env bash
# Who writes the code: ten finished slices, three writers, one sample each (2026-12-23).
#   code56.sh run LANE [CASE] | grade LANE BENCH | judge LANE BENCH | report BENCH      LANE is a, b or c
# Run from a squadron checkout nobody edits. The three case sets are separate benchmarks so three replays can run at once:
# one benchmark allows one live process. Aliases on 2026-12-23: sonnet-high claude-sonnet-5-6, opus-high claude-opus-5-6,
# sonnet5-high claude-sonnet-5-5. The judge, claude-fable-5-2 (high), is no writer.
set -euo pipefail
: "${SQ:?absolute path of the sq to run}"; unset CLAUDE_CODE_OAUTH_TOKEN ANTHROPIC_API_KEY
export PATH="$(dirname "$SQ"):$PATH"  # a replay starts the first sq on PATH, which must be this one
repos=(--repo "$HOME/source/repos/manta/squadron" --repo "$HOME/source/repos/manta/amoeba")
case $1 in
  run) "$SQ" benchmark run --set "code56-$2" --model sonnet-high --model opus-high --model sonnet5-high --samples 1 \
         --max-cost-per-replay 40 --max-cost "${MAX_COST:-250}" "${repos[@]}" ${3:+--case "$3"} ;;
  grade) "$SQ" benchmark grade "$3" --review-model haiku-xhigh --review-cost 1 --max-cost 40 "${repos[@]}" ;;
  judge) "$SQ" benchmark judge "$3" --judge-model fable-high --judge-cost 3 --max-cost 200 "${repos[@]}" ;;
  report) "$SQ" benchmark report "$2" ;;
esac
