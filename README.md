# QQQ paper bot: strategy P (long side) + TT (Turnaround Tuesday) on Alpaca PAPER

Sends real orders to an Alpaca **paper** account (fake money, real prices). Runs every weekday on a free Oracle
Cloud VM (cron, see "Running on the Oracle VM" below), so your laptop and phone can be off. GitHub's own scheduled
runs never fired, so GitHub Actions is now manual only (Run workflow). `alpaca.py` refuses any non-paper endpoint.

- **P (long only):** checks every 30 min from 10:00 to 15:30 New York time. Buys 82 QQQ when price breaks above the
  noise band and the VWAP, sells when it falls back, and is always flat at the close.
- **TT:** on Mondays at 15:48, if QQQ is below its 9-day average close, it buys 82 QQQ at the close and sells at
  Tuesday's close.
- 82 shares ≈ 1 MNQ, so the $ compare directly with the backtest. `bot_trades.csv` also shows each trade at $2,000
  account size.
- Kill rule and fills log: `KILL_RULE.md`. The rules are frozen in `signals.py`; `verify_bot.py` and
  `test_offline.py` (PC only) prove the bot trades exactly what was backtested.

## Setup (Mookwan does steps 1, 2, 4, 5, 6; never paste keys into a chat)
1. **Alpaca paper account:** sign up free at alpaca.markets. Paper trading needs no deposit. In the dashboard,
   make sure you're on the **Paper** account, then open **API Keys -> Generate New Keys**. Copy the Key and the Secret
   (the Secret is shown only once).
2. **Put the keys in `TradingCopilot\.env`** (two new lines, no quotes):
   ```
   ALPACA_API_KEY=your-paper-key
   ALPACA_SECRET_KEY=your-paper-secret
   ```
3. **Connection test** (no orders), from this folder: `..\venv\Scripts\python.exe bot.py status`. It should print
   the paper account, $100k equity and some QQQ bars. Claude can run this for you once the keys are in `.env`.
4. **New PUBLIC GitHub repo**, e.g. `qqq-paper-bot` (github.com/new, Public, no template). Upload: `bot.py`,
   `signals.py`, `alpaca.py`, `kill_limits.json`, `requirements.txt`, `KILL_RULE.md`, `README.md`, `.gitignore`.
   Then **Add file -> Create new file**, name it `.github/workflows/bot.yml` and paste that file's contents.
   (`verify_bot.py` and `test_offline.py` only work on the PC; leave them out.)
5. **Repo secrets:** Settings -> Secrets and variables -> Actions -> New repository secret:
   `ALPACA_API_KEY`, `ALPACA_SECRET_KEY`, and optionally `NTFY_TOPIC` (the same one as the shadow test gives
   phone pushes). Secrets stay hidden even in a public repo.
6. **Let it save results:** Settings -> Actions -> General -> Workflow permissions -> **Read and write** -> Save.
7. **First run:** Actions tab -> "QQQ paper bot" -> Run workflow -> session `status`. A green run that prints the
   paper account = ready. From then on it runs by itself every weekday (morning ~09:20, afternoon ~12:35 New York).

## Running on the Oracle VM (the real runner since 2026-12)
On the VM (Ubuntu): `git clone https://github.com/mookie1212/qqq-paper-bot.git && bash qqq-paper-bot/vm/setup_vm.sh`.
It installs Python, sets the box to New York time, makes `.env` (chmod 600, you fill it with `nano`), makes a
GitHub **deploy key** (add it under Settings -> Deploy keys with write access; it works for this repo only and
never expires) and adds two cron lines: `morning` 09:20 and `afternoon` 12:35, Mon-Fri.
`vm/run_session.sh` pulls the repo, runs the session, then commits `results/` back to GitHub, so GitHub's
`results/` (with `state.json`) is the one source of truth. Logs: `~/qqq-paper-bot/logs/`. Test:
`bash ~/qqq-paper-bot/vm/run_session.sh status` (no orders; writes `results/vm_status.md`).
Don't start `morning`/`afternoon` from the Actions tab while the VM runs, or orders could double.

## Files the bot writes (`results/`)
`REPORT.md` (summary), `bot_trades.csv`, `orders.csv`, `rule_vs_bot.csv`, `state.json` (positions, pauses),
`last_run.md`, `run_log.md`.
