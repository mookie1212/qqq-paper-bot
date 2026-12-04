# Discord-clone bot (QQQ 0DTE options, Alpaca PAPER = fake money)

Copies our best guess of the Discord "QQQ Trader" bots' rule so we can compare it trade by trade with their posts.
It is an **observation tool, not a tested strategy**. Research: `research/bot_reverse/trigger_report.md` (PC folder).

- **Rule (frozen, `clone_signals.py`):** on each closed 1-min QQQ bar from 09:33 to 10:00 New York time, if the bar's
  body is at least 0.5 x the average 1-min range of the last 14 bars and it closed in the top half (green) / bottom
  half (red) of its range -> buy 2 nearest-the-money 1DTE (next expiry, as the Discord bots do) **calls** (green) or **puts** (red). One trade at a time.
- **Exit:** QQQ +$0.20 in our favour (target), 1 x ATR against (stop), 15 min (time), flat by 15:50.
- It also logs every "broad" signal all day (same bar test, any time) without trading it, for matching.
- Only touches QQQ **option** positions; the P/TT bot's QQQ shares in the same paper account are never touched.

## How it runs
`.github/workflows/clone.yml`: a GitHub Actions job starts ~07:40 New York, waits for 09:30 and polls every minute.
GitHub stops a job after 6 h, so a second queued run takes over around 13:20 and runs to 16:00. Free (public repo).
Manual: Actions -> "Discord-clone bot" -> Run workflow -> `status` (no orders) or `live`.

## Files (`results_clone/`)
`signals.csv` (every signal bar: traded / skipped and why), `fills.csv` (paper fills, P&L, exit reason),
`run_log.md` (minute-by-minute log). Saved to the repo every 30 min and at the end of each run.

## Limits
Live bars come from Alpaca's free IEX feed (one exchange); the research used all-exchange (SIP) bars, so a few
signals can differ. Paper option fills are Alpaca's simulation, not real fills.
