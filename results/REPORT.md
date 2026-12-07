# QQQ paper bot (Alpaca paper, fake money): P long-only + TT

Updated 2026-12-07 16:17 New York. Size 82 QQQ shares per trade (~1 MNQ). Side column: same trade with a $2,000 account (whole shares).

| | P (long only) | TT |
|---|---|---|
| Closed trades | - | - |
| Win % | - | - |
| Profit factor | - | - |
| Net $ (82 shares) | - | - |
| Net $ ($2,000 account) | - | - |
| Worst drop / kill limit | 0 / 5,444 | 0 / 6,046 |
| Bot matched the rules (days) | - | 1/1 |
| Avg $ bot minus rules (fills) | - | - |
| Paused? | no | no |
| Open now | 0 | 82 |

Backtest for reference (training 2015-2025-10, 1 MNQ): P longs PF 1.44; TT PF 1.79 (TT holdout PF 1.23 on 25 trades). Fewer than ~100 trades can't tell edge from luck.


## Last run

- 12:35:05 afternoon session 2026-12-07 (market 09:30-16:00)
- 13:00:03 P 13:00: rule flat, holding 0
- 13:30:03 P 13:30: rule flat, holding 0
- 14:00:03 P 14:00: rule flat, holding 0
- 14:30:03 P 14:30: rule flat, holding 0
- 15:00:03 P 15:00: rule flat, holding 0
- 15:30:03 P 15:30: rule flat, holding 0
- 15:48:05 TT Monday: price at 15:48 643.60 vs 9-day average 654.12 -> BUY at the close
- 15:48:06 Close batch: TT buy 82 -> one MOC buy 82
- 16:17:01 PROBLEM: market-on-close order has no fill
- 16:17:01 TT bought 82 @ 643.55 at the close
