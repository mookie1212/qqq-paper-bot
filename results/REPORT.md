# QQQ paper bot (Alpaca paper, fake money): P long-only + TT

Updated 2026-12-18 16:17 New York. Size 82 QQQ shares per trade (~1 MNQ). Side column: same trade with a $2,000 account (whole shares).

| | P (long only) | TT |
|---|---|---|
| Closed trades | 4 | 1 |
| Win % | 50 | 0 |
| Profit factor | 3.45 | 0.00 |
| Net $ (82 shares) | +726 | -479 |
| Net $ ($2,000 account) | +23 | -18 |
| Worst drop / kill limit | 297 / 5,729 | 479 / 6,363 |
| Bot matched the rules (days) | 3/4 | 3/4 |
| Avg $ bot minus rules (fills) | -100.1 | +133.7 |
| Paused? | no | no |
| Open now | 0 | 0 |

Backtest for reference (training 2015-2025-10, 1 MNQ): P longs PF 1.44; TT PF 1.79 (TT holdout PF 1.23 on 25 trades). Fewer than ~100 trades can't tell edge from luck.

## Last 10 trades

| Strategy | In | Out | Entry | Exit | $ | $ ($2k acct) | Notes |
|---|---|---|---|---|---|---|---|
| P | 2026-12-11 11:00 | 2026-12-11 15:30 | 640.35 | 639.34 | -82 | -3 |  |
| P | 2026-12-14 10:30 | 2026-12-14 11:00 | 648.22 | 645.60 | -215 | -8 |  |
| TT | 2026-12-14 close | 2026-12-15 close | 633.01 | 627.17 | -479 | -18 |  |
| P | 2026-12-17 10:00 | 2026-12-17 close | 657.20 | 666.06 | +726 | +27 |  |
| P | 2026-12-18 11:30 | 2026-12-18 close | 673.79 | 677.41 | +297 | +7 |  |

## Last run

- 12:35:05 afternoon session 2026-12-18 (market 09:30-16:00)
- 13:00:03 P 13:00: rule long, holding 82
- 13:30:03 P 13:30: rule long, holding 82
- 14:00:03 P 14:00: rule long, holding 82
- 14:30:03 P 14:30: rule long, holding 82
- 15:00:03 P 15:00: rule long, holding 82
- 15:30:03 P 15:30: rule long, holding 82
- 15:59:23 Close batch: P sell 82 -> one MOC sell 82
- 16:17:00 P closed: 82 @ 673.79 -> 677.41 = +297$
- 16:17:01 Replay P: rules ['11:30->close'] (+330$), bot ['11:30->close'] (+297$)
