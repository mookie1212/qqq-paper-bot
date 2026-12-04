"""'Best partial' rule inferred from the Discord "QQQ Trader" bots (research/bot_reverse/HUNT_LOG.md).
v3 (2026-12-04): the bots use Alpaca IEX 1-min bars. Strongest trigger found: the close crossing the session VWAP
computed from IEX bars (typical price x volume from 09:30). On fit days: 51% precision vs the bots' common signal,
43% vs bot #3's current regime (Nov 9 on; ~40% is the ceiling since #3 takes a random-looking subset).

Evaluated on each closed 1-min QQQ IEX bar (index = bar start, New York time), regular session only.
  VWAP    = cumsum(((h+l+c)/3) * v) / cumsum(v) from 09:30
  TRADE   signal: close crosses VWAP (prev close on the other side) AND minute index <= 120 (bar starts 09:30..11:30)
          direction = side it crossed to: above -> CALL (long), below -> PUT (short)
  BROAD   (logged only, for matching): any VWAP cross all day, OR |close - prev close| >= $0.40 (v2 rule) all day
  ATR14 (exit stop) = mean high-low range of the previous 14 bars
Exit (on the underlying, a delta proxy of what the posts show): take profit when QQQ moved +$0.20 in favour
of the signal close, stop at 1.0 x ATR14 against, time stop 15 min, flat by 15:50.
"""
import numpy as np
import pandas as pd

TRADE_MAX_MINUTE = 120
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
    o, h, l, c, v = g.open, g.high, g.low, g.close, g.volume
    rng = (h - l)
    atr = rng.rolling(14, min_periods=3).mean().shift(1).fillna(rng.expanding().mean()).fillna(rng)
    vwap = ((h + l + c) / 3 * v).cumsum() / v.cumsum().replace(0, np.nan)
    side = np.sign(c - vwap)
    vx = pd.Series(np.where((side > 0) & (side.shift(1) <= 0), 1, np.where((side < 0) & (side.shift(1) >= 0), -1, 0)), index=g.index)
    move = c - prev_close.reindex(g.index)
    mdir = np.sign(move).fillna(0)
    d = pd.Series(np.where(vx != 0, vx, mdir), index=g.index)
    span = rng.replace(0, np.nan)
    extreme = np.where(d > 0, (c - l) / span, (h - c) / span)
    size = move.abs()
    minute = (g.index.hour * 60 + g.index.minute) - 570
    out = pd.DataFrame(dict(open=o, high=h, low=l, close=c, atr=atr.round(4), size=size.round(3),
                            extreme=np.round(extreme, 3), minute=minute, dir=d.astype(int),
                            vwap=vwap.round(4), vx=vx.astype(int)), index=g.index)
    out["trade"] = (out.vx != 0) & (out.minute <= TRADE_MAX_MINUTE)
    out["broad"] = (out.vx != 0) | ((mdir != 0) & (size >= MOVE_MIN)).fillna(False)
    return out
