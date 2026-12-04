#!/usr/bin/env bash
# One-time setup of the paper bot on an Oracle Always Free Ubuntu VM. Safe to run again.
#   git clone https://github.com/mookie1212/qqq-paper-bot.git && bash qqq-paper-bot/vm/setup_vm.sh
# It never asks for or prints a secret. You fill .env yourself afterwards (nano).
set -euo pipefail
cd "$(dirname "$0")/.."
BOT="$(pwd)"
echo "== Bot folder: $BOT"

echo "== 1/6 System packages + New York time zone"
sudo apt-get update -qq
sudo apt-get install -y -qq python3-venv python3-pip git tzdata cron >/dev/null
sudo timedatectl set-timezone America/New_York
sudo systemctl restart cron          # cron must reload the new time zone
echo "   time on this box: $(date)"

echo "== 2/6 Python environment"
[ -d venv ] || python3 -m venv venv
venv/bin/pip install -q --upgrade pip
venv/bin/pip install -q -r requirements.txt

echo "== 3/6 .env (keys stay only on this box, never in GitHub)"
if [ ! -f .env ]; then
  printf 'ALPACA_API_KEY=\nALPACA_SECRET_KEY=\nNTFY_TOPIC=\n' > .env
  echo "   made an empty .env; fill it with: nano $BOT/.env"
fi
chmod 600 .env
mkdir -p logs

echo "== 4/6 GitHub deploy key (lets this box save results/ to this one repo only)"
KEY=~/.ssh/qqq_bot_deploy
mkdir -p ~/.ssh && chmod 700 ~/.ssh
[ -f "$KEY" ] || ssh-keygen -t ed25519 -N "" -C "oracle-vm qqq-paper-bot" -f "$KEY" -q
if ! grep -q "Host github-qqq-bot" ~/.ssh/config 2>/dev/null; then
  printf 'Host github-qqq-bot\n  HostName github.com\n  User git\n  IdentityFile %s\n  IdentitiesOnly yes\n' "$KEY" >> ~/.ssh/config
  chmod 600 ~/.ssh/config
fi
ssh-keyscan -t ed25519 github.com 2>/dev/null >> ~/.ssh/known_hosts
sort -u ~/.ssh/known_hosts -o ~/.ssh/known_hosts
git remote set-url origin git@github-qqq-bot:mookie1212/qqq-paper-bot.git

echo "== 5/6 Schedule (cron, New York time, weekdays)"
CRON_M="20 9 * * 1-5 bash $BOT/vm/run_session.sh morning"
CRON_A="35 12 * * 1-5 bash $BOT/vm/run_session.sh afternoon"
( crontab -l 2>/dev/null | grep -v "vm/run_session.sh" || true; echo "$CRON_M"; echo "$CRON_A" ) | crontab -
crontab -l | grep run_session

echo "== 6/6 Done. Next steps:"
echo "   a) Add this PUBLIC key on GitHub: repo qqq-paper-bot -> Settings -> Deploy keys -> Add deploy key,"
echo "      title 'oracle-vm', paste the line below, TICK 'Allow write access', Add key:"
echo
cat "$KEY.pub"
echo
echo "   b) nano $BOT/.env   (paste your Alpaca PAPER key + secret after the = signs; Ctrl+O Enter Ctrl+X)"
echo "   c) bash $BOT/vm/run_session.sh status   (connection test, no orders; also tests saving to GitHub)"
