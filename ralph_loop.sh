#!/usr/bin/env bash
# Ralph loop for the sales-pipeline demo.
#
# Repeatedly invokes Claude Code non-interactively against tasks.json
# until every task's "passes" flag is true, or MAX_ITERATIONS is hit.
# This runs fully unattended (--dangerously-skip-permissions), so it
# must run under the sandbox runtime — see SANDBOX-SETUP.md — never
# bare on your host.
set -euo pipefail

MAX_ITERATIONS=8
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$REPO_DIR"

PROMPT='Read tasks.json. Work on the first task whose "passes" field is
false. When you believe that task is complete, run its "verify" command
yourself, confirm it actually succeeds, and only then flip that task'"'"'s
"passes" field to true in tasks.json. Do not set "passes" to true unless
you just ran the verify command and watched it succeed. Follow the
scope rules in CLAUDE.md. Work on exactly one task this turn, then
stop.'

for i in $(seq 1 "$MAX_ITERATIONS"); do
  echo "=== Ralph loop: iteration $i/$MAX_ITERATIONS ==="

  if ! grep -q '"passes": false' tasks.json; then
    echo "All tasks report passes: true. Stopping."
    exit 0
  fi

  npx @anthropic-ai/sandbox-runtime claude -p "$PROMPT" \
    --dangerously-skip-permissions

  echo "--- iteration $i finished, tasks.json now: ---"
  cat tasks.json
  echo
done

echo "Hit MAX_ITERATIONS ($MAX_ITERATIONS) without every task passing. Stopping."
exit 1
