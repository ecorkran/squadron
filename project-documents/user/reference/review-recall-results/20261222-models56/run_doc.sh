#!/usr/bin/env bash
# One document review on a mined case: run_doc.sh CASE ALIAS LABEL N. Skips if the output exists.
# SQ is the sq to run (absolute path). LABEL names the model, not the alias, so files stay true when aliases move.
# Case trees: ~/.config/squadron/reading-20261122/wt (../20261122-reading/prepare.py). Case list: ../20261116-mined/against.tsv.
set -euo pipefail
case=$1 alias=$2 label=$3 n=$4
here=$(cd "$(dirname "$0")" && pwd)
out="$here/out/$case-$label-$n.json" log="$here/logs/$case-$label-$n.log"
[ -s "$out" ] && exit 0
IFS=$'\t' read -r _ kind doc against < <(awk -F'\t' -v c="$case" '$1==c' "$here/../20261116-mined/against.tsv")
[ -n "${kind:-}" ] && [ -n "${doc:-}" ] || { echo "UNKNOWN CASE $case"; exit 1; }
args=("$kind" "$doc" --model "$alias" --no-save -v --output file --output-path "$out")
[ "$against" != "-" ] && args+=(--against "$against")
cd "$HOME/.config/squadron/reading-20261122/wt/$case"
start=$(date +%s)
"$SQ" review "${args[@]}" > "$log" 2>&1 || true  # non-zero on FAIL
if [ -s "$out" ]; then echo "done $case $label $n $(( $(date +%s) - start ))s"
else echo "NO OUTPUT $case $label $n: $(grep -m1 -i error "$log" || echo 'no error line in log')"; fi
