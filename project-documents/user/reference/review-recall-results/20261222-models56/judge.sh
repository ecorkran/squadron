#!/usr/bin/env bash
# Judge code review entries with one Claude model on the subscription: judge.sh PORT ENTRY=LABEL:RUN[@COMB] ...
# With @COMB the entry holds only the findings comb/<COMB>/ kept.
# Titles only, as every other entry. Entries are judged one after another: they share the harness's result files.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); martian="$here/../20261122-martian"; py="$here/../../../../../.venv/bin/python"
harness=${HARNESS:-$HOME/.config/squadron/martian-20261122/martian-dl/harness/offline}
port=$1; shift
unset CLAUDE_CODE_OAUTH_TOKEN ANTHROPIC_API_KEY
export MARTIAN_API_KEY=$(openssl rand -hex 16) MARTIAN_BASE_URL="http://127.0.0.1:$port" MARTIAN_MODEL=claude-sonnet-5-5
"$py" "$martian/judge_sdk_proxy.py" "$port" "$MARTIAN_MODEL" & proxy=$!
trap 'kill $proxy' EXIT
sleep 3
for e in "$@"; do
  spec=${e#*=} comb=-
  case "$spec" in *@*) comb=${spec#*@} spec=${spec%@*} ;; esac
  "$py" "$martian/convert.py" "$harness/results/benchmark_data.json" "${e%%=*}" "$spec" "$comb" CONCERN,FAIL title
done
cd "$harness"
for e in "$@"; do
  for step in step2_extract_comments step2_5_dedup_candidates step3_judge_comments; do
    uv run --no-project --with openai --with tqdm python "code_review_benchmark/$step.py" --tool "${e%%=*}" 2>&1 | tail -3
  done
  echo "JUDGED ${e%%=*}"
done
