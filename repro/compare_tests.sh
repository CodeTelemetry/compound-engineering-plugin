#!/usr/bin/env bash
# Runs the related tests with the fix and with the original scripts, and fails if a test fails only with the fix.
base=$1; files="tests/session-history-scripts.test.ts tests/session-history-parity.test.ts tests/skills/ce-retro-state.test.ts"
command -v bash; bash --version | head -1
run() { bun test $files > "$1.log" 2>&1; grep -aE '^\(fail\)' "$1.log" | tr -d '\r' | sed -E 's/ \[[0-9.]+ms\]$//' | sort -u > "$1.txt"; echo "$1:" $(grep -aE '^ *[0-9]+ (pass|fail|skip)' "$1.log" | tr -d '\r'); }
run with-fix; git checkout -q "$base" -- skills; run original
echo "Fail only on the original scripts:"; comm -13 with-fix.txt original.txt
echo "Fail only with the fix:"; comm -23 with-fix.txt original.txt | tee only.txt; [ ! -s only.txt ] && echo "(none)"
