#!/usr/bin/env bash
# Writer replays: 5 designs and 4 task files under 4 writers, reviewer haiku-xhigh, one revision round.
# Run from a checkout whose .squadron.toml sets its own metrology.store_dir, so drafts made under other prompts are not
# judged against these. Starts are 20 s apart (concurrent `cf init` calls race) and at most 8 run at once.
# Aliases on 2026-12-22: opus-high claude-opus-5-6, sonnet-high claude-sonnet-5-6, opus5-high claude-opus-5-5, fable-medium claude-fable-5-2.
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd); cd "$here/../../../../.."; unset CLAUDE_CODE_OAUTH_TOKEN ANTHROPIC_API_KEY
one() { local s=$SECONDS; "${SQ:?}" replay run --phase "$1" --slice "$2" --config "$3" --reviewer haiku-xhigh --max-revisions 1 --yes > "$here/writer-logs/$1-$2-$3.log" 2>&1; echo "exit $? $1 $2 $3 $((SECONDS - s))s"; }
for job in design:924 design:926 tasks:924 tasks:929 design:929 design:930 tasks:930 design:931 tasks:934; do
  for config in opus-high fable-medium opus5-high sonnet-high; do
    while [ "$(jobs -rp | wc -l)" -ge 8 ]; do sleep 5; done
    one "${job%%:*}" "${job#*:}" "$config" & sleep 20
  done
done
wait; echo ALL DONE
