#!/usr/bin/env bash
# One code review on a benchmark sandbox, with variants: run_review.sh <case-name> <alias> <n>. Skips if the output exists.
# REVIEW_LABEL names the output (default: the alias); REVIEW_RULES adds a rules file; REVIEW_NO_TOOLS=1 runs without tools.
# SQ is the sq to run (an absolute path); REVIEW_CASES is the cases file (default: cases.json, beside this script).
# REVIEW_SAVE=1 also writes the review's Recipe section to out/<case>-<label>-<n>.md, and a case needs both files.
set -euo pipefail
name=$1 alias=$2 n=$3
here=$(cd "$(dirname "$0")" && pwd)
label=${REVIEW_LABEL:-$alias}
out="$here/out/$name-$label-$n.json"
md="$here/out/$name-$label-$n.md"
log="$here/logs/$name-$label-$n.log"
sq=${SQ:-/Users/manta/.local/bin/sq}
cases=${REVIEW_CASES:-cases.json}
case "$cases" in /*) ;; *) cases="$here/$cases" ;; esac
have_output() { [ -s "$out" ] && { [ -z "${REVIEW_SAVE:-}" ] || [ -s "$md" ]; }; }
have_output && exit 0
read -r box base < <(python3 - "$cases" "$name" <<'PY'
import json, sys
for case in json.load(open(sys.argv[1])).values():
    if case["name"] == sys.argv[2]:
        print(case["sandbox"], case["base_local"])
PY
)
[ -d "${box:-}" ] || { echo "UNKNOWN CASE $name"; exit 1; }
# sq reads provider keys from the .env of its working directory; the sandbox has none, so load squadron's.
set -a; . "$here/../../../../../.env"; set +a
extra=()
[ -n "${REVIEW_RULES:-}" ] && extra+=(--rules "$REVIEW_RULES")
[ -n "${REVIEW_NO_TOOLS:-}" ] && extra+=(--no-tools)
if [ -n "${REVIEW_SAVE:-}" ]; then
  rm -f "$md"  # an earlier section must not pair with this run's review; the JSON stays until a run replaces it
  export COLUMNS=100000  # no table row of the printed Recipe section is wrapped
fi
cd "$box" || exit 1
start=$(date +%s)
"$sq" review code --diff "$base" --model "$alias" --no-save -v --output file --output-path "$out" --cwd . ${extra[@]+"${extra[@]}"} > "$log" 2>&1 || true  # non-zero on FAIL
if [ -n "${REVIEW_SAVE:-}" ]; then
  # A review with no slice number is never saved as a review file, so the section comes from what -v printed.
  python3 -I - "$log" "$md" <<'PY'
import os, pathlib, sys
log, md = map(pathlib.Path, sys.argv[1:3])
lines = log.read_text(errors="replace").split("\n")
starts = [i for i, line in enumerate(lines) if line == "## Recipe"]
if starts:
    part = md.with_name(md.name + ".part")
    part.write_text("\n".join(lines[starts[-1]:]))
    os.replace(part, md)
PY
fi
if have_output; then echo "done $name $label $n $(( $(date +%s) - start ))s"
elif [ -s "$out" ]; then echo "NO OUTPUT $name $label $n: no Recipe section in the log"
else echo "NO OUTPUT $name $label $n: $(grep -m1 -i 'error' "$log" || echo 'no error line in log')"; fi
