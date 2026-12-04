"""FROZEN 'best partial' rule inferred from the Discord "QQQ Trader" bots (research/bot_reverse/trigger_report.md).

Evaluated on each closed 1-min QQQ bar (index = bar start, New York time), regular session only.
  ATR14   = mean high-low range of the previous 14 bars (needs >= 3 bars, so the first signal bar is 09:33)
  size    = |close - open| / ATR14
  extreme = close position in the bar's range (green: (c-l)/(h-l); red: (h-c)/(h-l))
  TRADE   signal: minute index <= 30 (bar starts 09:30..10:00) AND size >= 0.5 AND extreme >= 0.5
  BROAD   signal (logged only, for matching): same but any minute 09:30..15:58
  direction = bar colour: green -> CALL (long), red -> PUT (short), doji -> none
Exit (on the underlying, a delta proxy of what the posts show): take profit when QQQ moved +$0.20 in favour
of the signal close, stop at 1.0 x ATR14 against, time stop 15 min, flat by 15:50.
"""
import numpy as np
import pandas as pd

TRADE_MAX_MINUTE = 30
SIZE_MIN = 0.5
EXTREME_MIN = 0.5
TP_USD = 0.20
SL_ATR = 1.0
TIME_STOP_MIN = 15


def signals(day_bars):
    """day_bars: one day's 1-min bars (tz-aware index, NY time). Returns a DataFrame per regular-session bar."""
    g = day_bars.between_time("09:30", "15:58")
    if g.empty:
        return pd.DataFrame()
    o, h, l, c = g.open, g.high, g.low, g.close
    rng = (h - l)
    atr = rng.rolling(14, min_periods=3).mean().shift(1)
    d = np.sign(c - o)
    span = rng.replace(0, np.nan)
    extreme = np.where(d > 0, (c - l) / span, (h - c) / span)
    size = (c - o).abs() / atr
    minute = (g.index.hour * 60 + g.index.minute) - 570
    broad = (d != 0) & (size >= SIZE_MIN) & (extreme >= EXTREME_MIN)
    out = pd.DataFrame(dict(open=o, high=h, low=l, close=c, atr=atr.round(4), size=size.round(3),
                            extreme=np.round(extreme, 3), minute=minute, dir=d.astype(int)), index=g.index)
    out["broad"] = broad.fillna(False).astype(bool)
    out["trade"] = out.broad & (out.minute <= TRADE_MAX_MINUTE)
    return out
