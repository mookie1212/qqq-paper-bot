"""'Best partial' rule inferred from the Discord "QQQ Trader" bots (research/bot_reverse/HUNT_LOG.md).
v2 (2026-12-04): the bots use Alpaca IEX 1-min bars; direction = IEX close vs previous close (96.8% match).

Evaluated on each closed 1-min QQQ IEX bar (index = bar start, New York time), regular session only.
  move    = close - previous bar's close
  TRADE   signal: minute index <= 30 (bar starts 09:30..10:00) AND |move| >= $0.40   (best simple rule, fit days)
  BROAD   signal (logged only, for matching): |move| >= $0.40 at any minute 09:30..15:58
  direction = sign(move): up -> CALL (long), down -> PUT (short)
  ATR14 (exit stop) = mean high-low range of the previous 14 bars
Exit (on the underlying, a delta proxy of what the posts show): take profit when QQQ moved +$0.20 in favour
of the signal close, stop at 1.0 x ATR14 against, time stop 15 min, flat by 15:50.
"""
import numpy as np
import pandas as pd

TRADE_MAX_MINUTE = 30
MOVE_MIN = 0.40
SIZE_MIN = MOVE_MIN          # kept for log text
EXTREME_MIN = 0.0
TP_USD = 0.20
SL_ATR = 1.0
TIME_STOP_MIN = 15


def signals(day_bars):
    """day_bars: one day's 1-min bars (tz-aware index, NY time). Returns a DataFrame per regular-session bar."""
    prev_close = day_bars.close.shift(1)          # includes the pre-market bar before 09:30 when present
    g = day_bars.between_time("09:30", "15:58")
    if g.empty:
        return pd.DataFrame()
    o, h, l, c = g.open, g.high, g.low, g.close
    rng = (h - l)
    atr = rng.rolling(14, min_periods=3).mean().shift(1).fillna(rng.expanding().mean()).fillna(rng)
    move = c - prev_close.reindex(g.index)
    d = np.sign(move).fillna(0)
    span = rng.replace(0, np.nan)
    extreme = np.where(d > 0, (c - l) / span, (h - c) / span)
    size = move.abs()
    minute = (g.index.hour * 60 + g.index.minute) - 570
    broad = (d != 0) & (size >= MOVE_MIN)
    out = pd.DataFrame(dict(open=o, high=h, low=l, close=c, atr=atr.round(4), size=size.round(3),
                            extreme=np.round(extreme, 3), minute=minute, dir=d.astype(int)), index=g.index)
    out["broad"] = broad.fillna(False).astype(bool)
    out["trade"] = out.broad & (out.minute <= TRADE_MAX_MINUTE)
    return out
