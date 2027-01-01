
## 2026-12-02 status
12:35:04 CRASH: HTTPError: 401 Client Error: Unauthorized for url: https://paper-api.alpaca.markets/v2/account

## 2026-12-02 status
12:36:40 CRASH: HTTPError: 401 Client Error: Unauthorized for url: https://paper-api.alpaca.markets/v2/account

## 2026-12-02 afternoon
12:43:14 afternoon session 2026-12-02 (market 09:30-16:00)
13:00:03 P 13:00: rule flat, holding 0
13:30:03 P 13:30: rule flat, holding 0
14:00:03 P 14:00: rule flat, holding 0
14:30:03 P 14:30: rule flat, holding 0
15:00:03 P 15:00: rule flat, holding 0
15:30:03 P 15:30: rule flat, holding 0
15:48:05 Close batch: nothing

## 2026-12-07 morning
09:20:06 morning session 2026-12-07 (market 09:30-16:00)
09:20:06 PROBLEM: the morning session of 2026-12-04 did not finish
10:00:03 P 10:00: rule flat, holding 0
10:30:03 P 10:30: rule flat, holding 0
11:00:03 P 11:00: rule flat, holding 0
11:30:03 P 11:30: rule flat, holding 0
12:00:03 P 12:00: rule flat, holding 0
12:30:03 P 12:30: rule flat, holding 0

## 2026-12-07 afternoon
12:35:05 afternoon session 2026-12-07 (market 09:30-16:00)
13:00:03 P 13:00: rule flat, holding 0
13:30:03 P 13:30: rule flat, holding 0
14:00:03 P 14:00: rule flat, holding 0
14:30:03 P 14:30: rule flat, holding 0
15:00:03 P 15:00: rule flat, holding 0
15:30:03 P 15:30: rule flat, holding 0
15:48:05 TT Monday: price at 15:48 643.60 vs 9-day average 654.12 -> BUY at the close
15:48:06 Close batch: TT buy 82 -> one MOC buy 82
16:17:01 PROBLEM: market-on-close order has no fill
16:17:01 TT bought 82 @ 643.55 at the close

## 2026-12-08 morning
09:20:05 morning session 2026-12-08 (market 09:30-16:00)
09:20:06 PROBLEM: Alpaca holds 0 QQQ but the bot's books say 82. All paused; check by hand.

## 2026-12-08 afternoon
12:35:05 afternoon session 2026-12-08 (market 09:30-16:00)
12:35:06 PROBLEM: Alpaca holds 0 QQQ but the bot's books say 82. All paused; check by hand.

## 2026-12-09 morning
09:20:06 morning session 2026-12-09 (market 09:30-16:00)
09:20:07 PROBLEM: Alpaca holds 0 QQQ but the bot's books say 82. All paused; check by hand.

## 2026-12-09 afternoon
12:35:05 afternoon session 2026-12-09 (market 09:30-16:00)
12:35:05 PROBLEM: Alpaca holds 0 QQQ but the bot's books say 82. All paused; check by hand.

## 2026-12-10 morning
09:20:05 morning session 2026-12-10 (market 09:30-16:00)
09:20:06 PROBLEM: Alpaca holds 0 QQQ but the bot's books say 82. All paused; check by hand.

## 2026-12-10 afternoon
12:35:05 afternoon session 2026-12-10 (market 09:30-16:00)
12:35:05 PROBLEM: Alpaca holds 0 QQQ but the bot's books say 82. All paused; check by hand.

## 2026-12-11 morning
09:20:05 morning session 2026-12-11 (market 09:30-16:00)
10:00:03 P 10:00: rule flat, holding 0
10:30:03 P 10:30: rule flat, holding 0
11:00:08 P 11:00: rule long -> BUY 82 @ 640.35
11:30:03 P 11:30: rule long, holding 82
12:00:03 P 12:00: rule long, holding 82
12:30:03 P 12:30: rule long, holding 82

## 2026-12-11 afternoon
12:35:05 afternoon session 2026-12-11 (market 09:30-16:00)
13:00:03 P 13:00: rule long, holding 82
13:30:03 P 13:30: rule long, holding 82
14:00:03 P 14:00: rule long, holding 82
14:30:03 P 14:30: rule long, holding 82
15:00:03 P 15:00: rule long, holding 82
15:30:07 P closed: 82 @ 640.35 -> 639.34 = -82$
15:48:05 Close batch: nothing
16:17:01 Replay P: rules ['10:30->15:30'] (+171$), bot ['11:00->15:30'] (-82$)

## 2026-12-14 morning
09:20:05 morning session 2026-12-14 (market 09:30-16:00)
10:00:03 P 10:00: rule flat, holding 0
10:30:13 P 10:30: rule long -> BUY 82 @ 648.22
11:00:10 P closed: 82 @ 648.22 -> 645.60 = -215$
11:30:03 P 11:30: rule flat, holding 0
12:00:03 P 12:00: rule flat, holding 0
12:30:03 P 12:30: rule short (not traded), holding 0

## 2026-12-14 afternoon
12:35:05 afternoon session 2026-12-14 (market 09:30-16:00)
13:00:03 P 13:00: rule flat, holding 0
13:30:03 P 13:30: rule flat, holding 0
14:00:03 P 14:00: rule flat, holding 0
14:30:03 P 14:30: rule flat, holding 0
15:00:03 P 15:00: rule flat, holding 0
15:30:03 P 15:30: rule flat, holding 0
15:48:05 TT Monday: price at 15:48 635.67 vs 9-day average 649.87 -> BUY at the close
15:59:23 Close batch: TT buy 82 -> one MOC buy 82
16:17:00 TT bought 82 @ 633.01 at the close
16:17:01 Replay P: rules ['10:30->11:00'] (-197$), bot ['10:30->11:00'] (-215$)

## 2026-12-15 morning
09:20:06 morning session 2026-12-15 (market 09:30-16:00)
10:00:03 P 10:00: rule flat, holding 0
10:30:03 P 10:30: rule flat, holding 0
11:00:03 P 11:00: rule flat, holding 0
11:30:03 P 11:30: rule flat, holding 0
12:00:03 P 12:00: rule flat, holding 0
12:30:03 P 12:30: rule flat, holding 0

## 2026-12-15 afternoon
12:35:05 afternoon session 2026-12-15 (market 09:30-16:00)
13:00:03 P 13:00: rule flat, holding 0
13:30:03 P 13:30: rule flat, holding 0
14:00:03 P 14:00: rule flat, holding 0
14:30:03 P 14:30: rule flat, holding 0
15:00:03 P 15:00: rule flat, holding 0
15:30:03 P 15:30: rule flat, holding 0
15:59:25 Close batch: TT sell 82 -> one MOC sell 82
16:17:00 TT closed: 82 @ 633.01 -> 627.17 = -479$

## 2026-12-16 morning
09:20:06 morning session 2026-12-16 (market 09:30-16:00)
10:00:03 P 10:00: rule flat, holding 0
10:30:03 P 10:30: rule flat, holding 0
11:00:03 P 11:00: rule flat, holding 0
11:30:03 P 11:30: rule flat, holding 0
12:00:03 P 12:00: rule flat, holding 0
12:30:03 P 12:30: rule flat, holding 0

## 2026-12-16 afternoon
12:35:05 afternoon session 2026-12-16 (market 09:30-16:00)
13:00:03 P 13:00: rule flat, holding 0
13:30:03 P 13:30: rule flat, holding 0
14:00:03 P 14:00: rule flat, holding 0
14:30:03 P 14:30: rule flat, holding 0
15:00:03 P 15:00: rule flat, holding 0
15:30:03 P 15:30: rule flat, holding 0
15:48:05 Close batch: nothing

## 2026-12-17 morning
09:20:05 morning session 2026-12-17 (market 09:30-16:00)
10:00:16 P 10:00: rule long -> BUY 82 @ 657.20
10:30:03 P 10:30: rule long, holding 82
11:00:03 P 11:00: rule long, holding 82
11:30:03 P 11:30: rule long, holding 82
12:00:03 P 12:00: rule long, holding 82
12:30:03 P 12:30: rule long, holding 82

## 2026-12-17 afternoon
12:35:05 afternoon session 2026-12-17 (market 09:30-16:00)
13:00:03 P 13:00: rule long, holding 82
13:30:03 P 13:30: rule long, holding 82
14:00:03 P 14:00: rule long, holding 82
14:30:03 P 14:30: rule long, holding 82
15:00:03 P 15:00: rule long, holding 82
15:30:03 P 15:30: rule long, holding 82
15:59:23 Close batch: P sell 82 -> one MOC sell 82
16:17:00 P closed: 82 @ 657.20 -> 666.06 = +726$
16:17:01 Replay P: rules ['10:00->close'] (+822$), bot ['10:00->close'] (+726$)

## 2026-12-18 morning
09:20:06 morning session 2026-12-18 (market 09:30-16:00)
10:00:03 P 10:00: rule flat, holding 0
10:30:03 P 10:30: rule flat, holding 0
11:00:03 P 11:00: rule flat, holding 0
11:30:08 P 11:30: rule long -> BUY 82 @ 673.79
12:00:03 P 12:00: rule long, holding 82
12:30:03 P 12:30: rule long, holding 82

## 2026-12-18 afternoon
12:35:05 afternoon session 2026-12-18 (market 09:30-16:00)
13:00:03 P 13:00: rule long, holding 82
13:30:03 P 13:30: rule long, holding 82
14:00:03 P 14:00: rule long, holding 82
14:30:03 P 14:30: rule long, holding 82
15:00:03 P 15:00: rule long, holding 82
15:30:03 P 15:30: rule long, holding 82
15:59:23 Close batch: P sell 82 -> one MOC sell 82
16:17:00 P closed: 82 @ 673.79 -> 677.41 = +297$
16:17:01 Replay P: rules ['11:30->close'] (+330$), bot ['11:30->close'] (+297$)

## 2026-12-21 morning
09:20:06 morning session 2026-12-21 (market 09:30-16:00)
10:00:03 P 10:00: rule flat, holding 0
10:30:03 P 10:30: rule flat, holding 0
11:00:03 P 11:00: rule flat, holding 0
11:30:03 P 11:30: rule flat, holding 0
12:00:03 P 12:00: rule flat, holding 0
12:30:03 P 12:30: rule flat, holding 0

## 2026-12-21 afternoon
12:35:05 afternoon session 2026-12-21 (market 09:30-16:00)
13:00:03 P 13:00: rule flat, holding 0
13:30:03 P 13:30: rule flat, holding 0
14:00:03 P 14:00: rule flat, holding 0
14:30:03 P 14:30: rule flat, holding 0
15:00:03 P 15:00: rule flat, holding 0
15:30:03 P 15:30: rule flat, holding 0
15:48:05 TT Monday: price at 15:48 676.41 vs 9-day average 649.49 -> no trade
15:48:05 Close batch: nothing

## 2026-12-22 morning
09:20:06 morning session 2026-12-22 (market 09:30-16:00)
10:00:03 P 10:00: rule flat, holding 0
10:30:03 P 10:30: rule flat, holding 0
11:00:03 P 11:00: rule flat, holding 0
11:30:03 P 11:30: rule flat, holding 0
12:00:03 P 12:00: rule flat, holding 0
12:30:03 P 12:30: rule short (not traded), holding 0

## 2026-12-22 afternoon
12:35:05 afternoon session 2026-12-22 (market 09:30-16:00)
13:00:03 P 13:00: rule flat, holding 0
13:30:03 P 13:30: rule flat, holding 0
14:00:03 P 14:00: rule flat, holding 0
14:30:03 P 14:30: rule flat, holding 0
15:00:03 P 15:00: rule flat, holding 0
15:30:03 P 15:30: rule flat, holding 0
15:48:05 Close batch: nothing

## 2026-12-23 morning
09:20:04 morning session 2026-12-23 (market 09:30-16:00)
10:00:03 P 10:00: rule flat, holding 0
10:30:03 P 10:30: rule flat, holding 0
11:00:03 P 11:00: rule flat, holding 0
11:30:03 P 11:30: rule flat, holding 0
12:00:31 P 12:00: last bar 11:59 not in the data yet; deciding with what's there
12:00:31 P 12:00: rule flat, holding 0
12:30:03 P 12:30: rule flat, holding 0

## 2026-12-23 afternoon
12:35:05 afternoon session 2026-12-23 (market 09:30-16:00)
13:00:03 P 13:00: rule flat, holding 0
13:30:03 P 13:30: rule flat, holding 0
14:00:03 P 14:00: rule flat, holding 0
14:30:03 P 14:30: rule flat, holding 0
15:00:03 P 15:00: rule flat, holding 0
15:30:03 P 15:30: rule flat, holding 0
15:48:05 Close batch: nothing

## 2026-12-24 morning
09:20:06 morning session 2026-12-24 (market 09:30-13:00)
09:20:12 Half day (close 13:00): P doesn't trade half days (as in the backtest).

## 2026-12-24 afternoon
12:35:05 afternoon session 2026-12-24 (market 09:30-13:00)
12:35:11 Half day (close 13:00): P doesn't trade half days (as in the backtest).
13:17:01 CRASH: HTTPError: 403 Client Error: Forbidden for url: https://data.alpaca.markets/v2/stocks/QQQ/bars?timeframe=1Min&start=2026-12-24T14%3A30%3A00%2B00%3A00&end=2026-12-24T21%3A00%3A00%2B00%3A00&feed=sip&limit=10000&adjustment=raw

## 2026-12-25 morning
09:20:05 2026-12-25: market closed. Nothing to do.

## 2026-12-25 afternoon
12:35:04 2026-12-25: market closed. Nothing to do.

## 2026-12-28 morning
09:20:06 morning session 2026-12-28 (market 09:30-16:00)
10:00:03 P 10:00: rule flat, holding 0
10:30:03 P 10:30: rule flat, holding 0
11:00:03 P 11:00: rule flat, holding 0
11:30:03 P 11:30: rule flat, holding 0
12:00:03 P 12:00: rule flat, holding 0
12:30:03 P 12:30: rule flat, holding 0

## 2026-12-28 afternoon
12:35:05 afternoon session 2026-12-28 (market 09:30-16:00)
13:00:03 P 13:00: rule flat, holding 0
13:30:03 P 13:30: rule flat, holding 0
14:00:03 P 14:00: rule flat, holding 0
14:30:03 P 14:30: rule flat, holding 0
15:00:03 P 15:00: rule flat, holding 0
15:30:03 P 15:30: rule flat, holding 0
15:48:05 TT Monday: price at 15:48 677.60 vs 9-day average 665.78 -> no trade
15:48:05 Close batch: nothing

## 2026-12-29 morning
09:20:05 morning session 2026-12-29 (market 09:30-16:00)
10:00:03 P 10:00: rule flat, holding 0
10:30:03 P 10:30: rule flat, holding 0
11:00:03 P 11:00: rule flat, holding 0
11:30:03 P 11:30: rule flat, holding 0
12:00:30 P 12:00: last bar 11:59 not in the data yet; deciding with what's there
12:00:30 P 12:00: rule flat, holding 0
12:30:03 P 12:30: rule flat, holding 0

## 2026-12-29 afternoon
12:35:05 afternoon session 2026-12-29 (market 09:30-16:00)
13:00:03 P 13:00: rule flat, holding 0
13:30:03 P 13:30: rule flat, holding 0
14:00:03 P 14:00: rule flat, holding 0
14:30:03 P 14:30: rule flat, holding 0
15:00:03 P 15:00: rule flat, holding 0
15:30:03 P 15:30: rule flat, holding 0
15:48:05 Close batch: nothing

## 2026-12-30 morning
09:20:05 morning session 2026-12-30 (market 09:30-16:00)
10:00:03 P 10:00: rule flat, holding 0
10:30:03 P 10:30: rule flat, holding 0
11:00:03 P 11:00: rule flat, holding 0
11:30:03 P 11:30: rule flat, holding 0
12:00:03 P 12:00: rule flat, holding 0
12:30:03 P 12:30: rule flat, holding 0

## 2026-12-30 afternoon
12:35:04 afternoon session 2026-12-30 (market 09:30-16:00)
13:00:03 P 13:00: rule flat, holding 0
13:30:03 P 13:30: rule flat, holding 0
14:00:03 P 14:00: rule short (not traded), holding 0
14:30:03 P 14:30: rule short (not traded), holding 0
15:00:03 P 15:00: rule short (not traded), holding 0
15:30:03 P 15:30: rule flat, holding 0
15:48:05 Close batch: nothing

## 2026-12-31 morning
09:20:06 morning session 2026-12-31 (market 09:30-16:00)
10:00:03 P 10:00: rule flat, holding 0
10:30:30 P 10:30: last bar 10:29 not in the data yet; deciding with what's there
10:30:30 P 10:30: rule short (not traded), holding 0
11:00:03 P 11:00: rule short (not traded), holding 0
11:30:03 P 11:30: rule short (not traded), holding 0
12:00:03 P 12:00: rule short (not traded), holding 0
12:30:03 P 12:30: rule short (not traded), holding 0

## 2026-12-31 afternoon
12:35:04 afternoon session 2026-12-31 (market 09:30-16:00)
13:00:03 P 13:00: rule short (not traded), holding 0
13:30:03 P 13:30: rule short (not traded), holding 0
14:00:03 P 14:00: rule short (not traded), holding 0
14:30:03 P 14:30: rule short (not traded), holding 0
15:00:03 P 15:00: rule short (not traded), holding 0
15:30:03 P 15:30: rule flat, holding 0
15:48:05 Close batch: nothing

## 2027-01-01 morning
09:20:06 2027-01-01: market closed. Nothing to do.

## 2027-01-01 afternoon
12:35:04 2027-01-01: market closed. Nothing to do.
