# Kill rule and fills log (written 2026-12-03, BEFORE the first paper order)

Fixed in advance so a losing stretch can't talk us into changing rules mid-way. The bot checks rules 1-4
itself every evening (`bot.py kill_check`, limits in `kill_limits.json`). Paper only: fake money.

## What gets paused, and when
1. **Drawdown (tightened 2026-12-30, Mookwan's yes).** If a strategy's closed paper trades fall too far below their best
   point, it pauses. The lines come from its own training trades, reshuffled into 20,000 made-up years
   (`backtester/kill_lines.py`, plan `research/kill_lines_plan.md`). As a share of the position's value:
   - P long-only: warning at 5.3%, **stop at 7.8%** (82 QQQ at $600: about $2,600 and **$3,800**; was 10.3%, $5,100)
   - TT: warning at 4.6%, **stop at 6.8%** (about $2,200 and **$3,300**; was 11.4%, $5,600)
   A healthy bot gets past the stop in about 1 year in 100. The warning only sends a message.
   The lines were set from training data, without looking at the paper results.
   The bot recomputes the dollar limit every evening with the current QQQ price.
2. **Bot doesn't do what the rules say.** Every evening the bot reruns the frozen rules on full-market (SIP) data and
   compares that with what it actually did (`results/rule_vs_bot.csv`). For P, more than 3 mismatching days among
   its last 20 rows pauses P. That points to a data or code problem: fix the plumbing, never the rules.
   TT is decided at 15:48 with the price at that moment (the close order must go in before 15:50), so about 5% of
   Mondays differ from the real-close decision. That's expected and only reviewed, not counted.
3. **Missed sessions.** 3 or more sessions that didn't finish within 2 weeks pauses both.
4. **Broker and bot disagree.** If Alpaca's QQQ position isn't what the bot's books say, both pause. Check by hand.

"Paused" = no new entries; a trade already open still exits by its own rule. To resume: write down why in
`Backtester_Project_Notes.md`, then set `"paused"` back to `""` in `results/state.json` (edit it on GitHub).

## Reviews (by hand, not automatic)
5. **After 50 closed trades** of a strategy: compare its paper results with the backtest's normal range (same
   method as the P shadow test). Below the 5th percentile = stop and review. Per the project rules: a fail = stop,
   no variants.
6. **Before anything beyond paper** (a real account or a prop account): at least 3 months and 50+ P trades with
   no kill triggered, and Mookwan's own decision. Rules are never changed because of paper results.

## Fills-vs-backtest log (`results/`)
- `orders.csv`: every order: time, id, side, quantity, type, status, fill price.
- `bot_trades.csv`: every closed trade: in/out time, fill prices, $ at 82 shares, and the same trade with a $2,000
  account (whole shares) as a side column.
- `rule_vs_bot.csv`: one row per strategy per day with any trade: what the frozen rules did on full-market data
  vs what the bot did, both P&Ls and the difference (= the cost of IEX data, late starts and real fills).
- `REPORT.md`: the summary page; `last_run.md` / `run_log.md`: what each session did.

## Known, accepted differences from the backtest
- Instrument: backtest = NQ futures; bot = QQQ (the ETF that tracks the same index). P's bands are percentages,
  so they carry over; QQQ pays small dividends (NQ doesn't).
- Live P decisions use IEX prices (one exchange; the free plan has no live full-market feed). The nightly replay
  on full-market data measures what that costs.
- TT decided at 15:48 instead of the close. On training data this flips 26 Mondays: 189 trades instead of 205,
  PF 1.98 instead of 1.79 (`verify_bot.py`). Exits are market-on-close orders (the closing auction price),
  where the backtest used the last 1-minute bar.
- Half-days: P doesn't trade them (as in the backtest). A TT position is still closed at the early close.
  TT on a half-day Monday is skipped (very rare).
