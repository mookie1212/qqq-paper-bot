# QQQ paper bot (Alpaca paper, fake money): P long-only + TT

Updated 2026-12-14 16:17 New York. Size 82 QQQ shares per trade (~1 MNQ). Side column: same trade with a $2,000 account (whole shares).

| | P (long only) | TT |
|---|---|---|
| Closed trades | 2 | - |
| Win % | 0 | - |
| Profit factor | 0.00 | - |
| Net $ (82 shares) | -297 | - |
| Net $ ($2,000 account) | -11 | - |
| Worst drop / kill limit | 297 / 5,340 | 0 / 5,931 |
| Bot matched the rules (days) | 1/2 | 2/3 |
| Avg $ bot minus rules (fills) | -135.8 | +300.9 |
| Paused? | no | no |
| Open now | 0 | 82 |

Backtest for reference (training 2015-2025-10, 1 MNQ): P longs PF 1.44; TT PF 1.79 (TT holdout PF 1.23 on 25 trades). Fewer than ~100 trades can't tell edge from luck.

## Last 10 trades

| Strategy | In | Out | Entry | Exit | $ | $ ($2k acct) | Notes |
|---|---|---|---|---|---|---|---|
| P | 2026-12-11 11:00 | 2026-12-11 15:30 | 640.35 | 639.34 | -82 | -3 |  |
| P | 2026-12-14 10:30 | 2026-12-14 11:00 | 648.22 | 645.60 | -215 | -8 |  |

## Last run

- 12:35:05 afternoon session 2026-12-14 (market 09:30-16:00)
- 13:00:03 P 13:00: rule flat, holding 0
- 13:30:03 P 13:30: rule flat, holding 0
- 14:00:03 P 14:00: rule flat, holding 0
- 14:30:03 P 14:30: rule flat, holding 0
- 15:00:03 P 15:00: rule flat, holding 0
- 15:30:03 P 15:30: rule flat, holding 0
- 15:48:05 TT Monday: price at 15:48 635.67 vs 9-day average 649.87 -> BUY at the close
- 15:59:23 Close batch: TT buy 82 -> one MOC buy 82
- 16:17:00 TT bought 82 @ 633.01 at the close
- 16:17:01 Replay P: rules ['10:30->11:00'] (-197$), bot ['10:30->11:00'] (-215$)
