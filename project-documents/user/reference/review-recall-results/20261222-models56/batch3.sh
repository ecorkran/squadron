#!/usr/bin/env bash
# More document reviews: the default reviewer on the current templates, then a second run of the 5.6 models.
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd); export SQ=${SQ:?}; unset CLAUDE_CODE_OAUTH_TOKEN ANTHROPIC_API_KEY
docs() { cut -f1 "$here/../20261116-mined/against.tsv" | xargs -P "$4" -I{} "$here/run_doc.sh" {} "$1" "$2" "$3"; }
docs haiku-xhigh haiku55-xhigh 1 4
while pgrep -f "$here/batch.sh" >/dev/null; do sleep 10; done
docs opus-high opus56-high 2 3 & docs sonnet-high sonnet56-high 2 3 & wait
echo ALL DONE
