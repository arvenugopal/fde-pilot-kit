#!/usr/bin/env bash
# Each lab prints exactly what its expected_output.txt says.
# Run from the repo root: bash handbook/build/check_lab_outputs.sh
set -uo pipefail
fail=0
for dir in handbook/labs/*/; do
  exp="$dir/expected_output.txt"
  [ -f "$exp" ] || continue
  if [ -f "$dir/demo.py" ]; then cmd="$dir/demo.py"; else cmd="$dir/solution.py"; fi
  if diff -u "$exp" <(python3 "$cmd" 2>/dev/null) >/tmp/labdiff.txt; then
    echo "ok    $(basename "$dir")"
  else
    echo "DIFF  $(basename "$dir")"; head -20 /tmp/labdiff.txt; fail=1
  fi
done
exit $fail
