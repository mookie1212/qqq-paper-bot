# QQQ paper bot: strategy P (long side) + TT (Turnaround Tuesday) on Alpaca PAPER

Sends real orders to an Alpaca **paper** account (fake money, real prices). Runs on GitHub Actions every weekday,
so your laptop and phone can be off. `alpaca.py` refuses any non-paper endpoint.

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

## Files the bot writes (`results/`)
`REPORT.md` (summary), `bot_trades.csv`, `orders.csv`, `rule_vs_bot.csv`, `state.json` (positions, pauses),
`last_run.md`, `run_log.md`.
