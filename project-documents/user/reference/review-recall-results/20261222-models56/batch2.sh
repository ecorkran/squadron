#!/usr/bin/env bash
# Second run of the 5.6 code reviews: one run of a reviewer varies by several points of recall.
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd); export SQ=${SQ:?}; unset CLAUDE_CODE_OAUTH_TOKEN ANTHROPIC_API_KEY
code() { REVIEW_LABEL=$2 RUN=2 python3 "$here/../20261122-martian/batch.py" "$1" 4 'usage limit|session limit|hit your limit'; }
code opus-high opus56-high & code sonnet-high sonnet56-high & wait; echo ALL DONE
