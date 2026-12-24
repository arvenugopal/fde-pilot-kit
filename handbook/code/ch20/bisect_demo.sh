#!/bin/sh
# Builds a small repository with a bug in one commit, then finds it.
set -e
repo=$(mktemp -d)
trap 'rm -rf "$repo"' EXIT
cd "$repo"
git init -q -b main .
git config user.name demo
git config user.email demo@example.invalid
git config commit.gpgsign false
echo 'assert __import__("vat").net(119) == 100' > check.py
for n in $(seq 1 64); do
  if [ "$n" -lt 42 ]; then
    echo "def net(gross): return round(gross / 1.19)  # v$n" > vat.py
  else
    echo "def net(gross): return round(gross * 0.81)  # v$n" > vat.py
  fi
  git add . && git commit -q -m "change number $n"
done
export PYTHONDONTWRITEBYTECODE=1
# [region commands]
git bisect start
git bisect bad HEAD                      # today it is broken
git bisect good HEAD~63                  # here it still worked
git bisect run python3 check.py          # exit code 0 means good
# [end commands]
