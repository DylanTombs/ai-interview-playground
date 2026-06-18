#!/usr/bin/env bash
# Reset the repo to a scenario's clean starting state on a fresh practice
# branch, start the session timer, and surface the scenario prompt.
#
# Usage: scripts/new_session.sh <scenario_id>
# <scenario_id> may be the full directory name (e.g. 01-phantom-availability)
# or any unambiguous prefix (e.g. 01, phantom).
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

if [ $# -ne 1 ]; then
  echo "Usage: $0 <scenario_id>" >&2
  echo "Available scenarios:" >&2
  for dir in scenarios/*/; do
    basename "$dir" >&2
  done
  exit 1
fi

QUERY="$1"

if [ -f .session_state ]; then
  echo "A session is already in progress (see .session_state)." >&2
  echo "Run scripts/end_session.sh first, or remove .session_state to discard it." >&2
  exit 1
fi

if ! git diff --quiet || ! git diff --cached --quiet; then
  echo "You have uncommitted changes. Commit, stash, or discard them before starting a new session." >&2
  exit 1
fi

MATCHES=()
for dir in scenarios/*/; do
  name="$(basename "$dir")"
  case "$name" in
    "$QUERY"*) MATCHES+=("$name") ;;
  esac
done

if [ "${#MATCHES[@]}" -eq 0 ]; then
  echo "No scenario matches '$QUERY'. Available scenarios:" >&2
  for dir in scenarios/*/; do
    basename "$dir" >&2
  done
  exit 1
elif [ "${#MATCHES[@]}" -gt 1 ]; then
  echo "'$QUERY' matches more than one scenario:" >&2
  printf '  %s\n' "${MATCHES[@]}" >&2
  exit 1
fi

SCENARIO_ID="${MATCHES[0]}"
BRANCH_POINT="scenario/$SCENARIO_ID"

if ! git show-ref --verify --quiet "refs/heads/$BRANCH_POINT"; then
  echo "Expected branch '$BRANCH_POINT' does not exist." >&2
  exit 1
fi

TIMESTAMP="$(date +%Y%m%d-%H%M%S)"
PRACTICE_BRANCH="practice/$SCENARIO_ID-$TIMESTAMP"

git checkout -q "$BRANCH_POINT"
git checkout -q -b "$PRACTICE_BRANCH"

cp "scenarios/$SCENARIO_ID/spec.md" SCENARIO.md

START_EPOCH="$(date +%s)"
cat > .session_state <<EOF
scenario_id=$SCENARIO_ID
branch=$PRACTICE_BRANCH
start_epoch=$START_EPOCH
start_human="$(date)"
EOF

TIME_BOX="$(grep -m1 -i "suggested time box" "scenarios/$SCENARIO_ID/spec.md" || true)"

echo "=============================================="
echo "Scenario:   $SCENARIO_ID"
echo "Branch:     $PRACTICE_BRANCH"
echo "Started:    $(date)"
[ -n "$TIME_BOX" ] && echo "$TIME_BOX"
echo "Prompt:     SCENARIO.md (also open in your editor)"
echo "=============================================="
echo "Do NOT open scenarios/$SCENARIO_ID/answer_key.md until you're done."
echo "When finished (or time's up), run: scripts/end_session.sh"

if [ -n "${EDITOR:-}" ]; then
  "$EDITOR" SCENARIO.md || true
elif command -v code >/dev/null 2>&1; then
  code SCENARIO.md || true
fi
