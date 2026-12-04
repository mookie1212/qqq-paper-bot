#!/usr/bin/env bash
# Runs one bot session on the Oracle VM and saves results/ to GitHub. cron calls it:
#   bash ~/qqq-paper-bot/vm/run_session.sh morning|afternoon|status
# GitHub's copy of results/ (state.json included) is the single source: pull before, push after.
set -uo pipefail
S="${1:-status}"
cd "$(dirname "$0")/.."
mkdir -p logs
LOG="logs/$S.log"
exec >> "$LOG" 2>&1
echo; echo "===== $(date '+%F %T %Z') $S"

# Only one session at a time (they share results/state.json). Wait up to 20 min for the other one.
exec 9>/tmp/qqq_paper_bot.lock
flock -w 1200 9 || { echo "Another session is still running; giving up."; exit 1; }

git_save() {
  git add results
  if git diff --cached --quiet; then echo "Nothing new to save."; return; fi
  git -c user.name="paper-bot (oracle vm)" -c user.email="paper-bot@users.noreply.github.com" \
      commit -q -m "VM run $S $(date '+%F_%H%M')"
  for i in 1 2 3; do
    git pull -q --rebase origin main && git push -q origin HEAD:main && { echo "Saved to GitHub."; return; }
    sleep 20
  done
  echo "PROBLEM: could not push results to GitHub (they stay on the VM and go up next run)."
}

# Latest code + results from GitHub (code changes come in via push_to_github.py).
git pull -q --rebase origin main || echo "PROBLEM: git pull failed; running with the local copy."
venv/bin/pip install -q -r requirements.txt

set -a; . ./.env; set +a              # ALPACA_* and NTFY_TOPIC
venv/bin/python -W ignore bot.py "$S"
RC=$?
echo "bot.py $S exit code $RC"

if [ "$S" = "status" ]; then          # proof the VM is alive, no account details (the repo is public)
  mkdir -p results
  echo "VM status check $(date '+%F %T %Z'): $([ $RC -eq 0 ] && echo OK || echo FAILED, exit $RC)" > results/vm_status.md
fi
git_save
tail -n 2000 "$LOG" > "$LOG.tmp" && mv "$LOG.tmp" "$LOG"   # keep the log small
exit $RC
