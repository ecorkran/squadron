#!/usr/bin/env bash
# Judge the writer drafts pairwise, both orders, with two judges: judge_writers.sh (run where writers.sh ran).
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd); cd "$here/../../../../.."; unset CLAUDE_CODE_OAUTH_TOKEN ANTHROPIC_API_KEY
for judge in opus5-high fable-high; do for j in design:924 design:926 design:929 design:930 design:931 tasks:924 tasks:929 tasks:930 tasks:934; do echo "$judge ${j%%:*} ${j#*:}"; done; done |
  xargs -P 6 -L 1 sh -c '"$SQ" replay judge --judge "$0" --phase "$1" --slice "$2" --yes > "'"$here"'/writer-logs/judge-$0-$1-$2.log" 2>&1; echo "exit $? $0 $1 $2"'
echo ALL DONE
