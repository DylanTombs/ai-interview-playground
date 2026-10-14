#!/usr/bin/env bash
# Stop the session timer, collect a self-assessment, and append a
# structured entry to sessions/log.md.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

if [ ! -f .session_state ]; then
  echo "No session in progress (.session_state not found). Run scripts/new_session.sh first." >&2
  exit 1
fi

# shellcheck source=/dev/null
source .session_state

END_EPOCH="$(date +%s)"
ELAPSED_SECONDS=$((END_EPOCH - start_epoch))
ELAPSED_MIN=$((ELAPSED_SECONDS / 60))
ELAPSED_SEC=$((ELAPSED_SECONDS % 60))

TIME_BOX="$(grep -m1 -i "suggested time box" "scenarios/$scenario_id/spec.md" 2>/dev/null | sed 's/\*\*//g' || true)"

echo "=============================================="
echo "Scenario:   $scenario_id"
echo "Branch:     $branch"
echo "Started:    $start_human"
echo "Finished:   $(date)"
echo "Elapsed:    ${ELAPSED_MIN}m ${ELAPSED_SEC}s"
[ -n "$TIME_BOX" ] && echo "$TIME_BOX"
echo "=============================================="
echo
echo "Paste your self-assessment below (see RUBRIC.md's checklist)."
echo "End input with an empty line followed by Ctrl-D:"
echo

NOTES="$(cat)"

LOG_FILE="sessions/log.md"
{
  echo ""
  echo "## $(date '+%Y-%m-%d %H:%M') — $scenario_id"
  echo "- Branch: $branch"
  echo "- Time taken: ${ELAPSED_MIN}m ${ELAPSED_SEC}s"
  [ -n "$TIME_BOX" ] && echo "- $TIME_BOX"
  echo "- Self-assessment:"
  echo '```'
  echo "$NOTES"
  echo '```'
} >> "$LOG_FILE"

rm -f .session_state

PYTHON="$REPO_ROOT/.venv/bin/python"
[ -x "$PYTHON" ] || PYTHON="python3"
echo
read -r -p "Grade this session with Claude against RUBRIC.md? [y/N] " GRADE </dev/tty || GRADE="n"
if [[ "$GRADE" =~ ^[Yy]$ ]]; then
  NOTES_FILE="$(mktemp)"
  printf '%s\n' "$NOTES" > "$NOTES_FILE"
  "$PYTHON" -m practice.grader --scenario "$scenario_id" --branch "$branch" \
    --minutes "$ELAPSED_MIN" --notes-file "$NOTES_FILE" || echo "Grading failed; your log entry is saved."
  rm -f "$NOTES_FILE"
fi

echo
echo "Logged to $LOG_FILE."
echo "Now open scenarios/$scenario_id/answer_key.md and compare against RUBRIC.md."
