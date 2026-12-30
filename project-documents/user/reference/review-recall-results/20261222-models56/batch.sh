#!/usr/bin/env bash
# The review runs, code and document reviews on 5.6, then document reviews on 5.5 as the control
# (the slice and tasks templates changed after the stored 5.5 runs). Finished cases are skipped, so rerun it after a stop.
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd)
export SQ=${SQ:?absolute path of the sq to run}
unset CLAUDE_CODE_OAUTH_TOKEN ANTHROPIC_API_KEY  # the subscription login, not a session token
martian="$here/../20261122-martian"
code() { REVIEW_LABEL=$2 RUN=$3 python3 "$martian/batch.py" "$1" 3 'usage limit|session limit|hit your limit'; }
docs() { cut -f1 "$here/../20261116-mined/against.tsv" | xargs -P 3 -I{} "$here/run_doc.sh" {} "$1" "$2" "$3"; }
code opus-high opus56-high 1 & code sonnet-high sonnet56-high 1 &
docs opus-high opus56-high 1 & docs sonnet-high sonnet56-high 1 & wait
docs opus5-high opus55-high 1 & docs sonnet5-high sonnet55-high 1 & wait
echo ALL DONE
