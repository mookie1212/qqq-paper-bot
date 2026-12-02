"""
Frozen signal code for the Alpaca paper bot. RULES MUST NOT CHANGE.

Part 1 (copied unchanged, do not edit; verify_bot.py checks they still match the backtest):
  - prepare, build_matrix, sigma_lookback, vwap_at, run_paper   from backtester/research_noise.py (P)
    (via shadow_bot/noise_p.py, which is itself verified against the holdout trades)
  - daily                                                       from backtester/research_reels4.py
  - run_tt                                                      from backtester/research_batch5.py (TT)

Part 2 (live helpers): feed the frozen functions with the data a bot has at decision time and read off
what they say. They never re-implement a rule; they only build inputs and read outputs.
"""
import numpy as np
import pandas as pd

ET = "America/New_York"
NMIN = 390                      # bars 09:30 ... 15:59
CHECKS = list(range(30, 361, 30))   # P's check minutes: 10:00 ... 15:30 (k = minutes after 09:30)


# ================================================================== Part 1: frozen copies
def prepare(df):
    """df: index = UTC timestamps, columns open/high/low/close/volume/instrument_id."""
    df = df.sort_index()
    df = df[~df.index.duplicated(keep="last")]
    if df.index.tz is None:
        df.index = df.index.tz_localize("UTC")
    et = df.index.tz_convert(ET)
    df = df.copy()
    df["et"] = et
    df["mod"] = et.hour * 60 + et.minute
    return df


def build_matrix(df):
    rth = df[(df["mod"] >= 570) & (df["mod"] < 960)]
    day = rth["et"].dt.tz_localize(None).dt.normalize().to_numpy().astype("datetime64[ns]")
    k = (rth["mod"] - 570).to_numpy()
    days = np.unique(day)
    di = np.searchsorted(days, day)
    nd = len(days)
    M = {c: np.full((nd, NMIN), np.nan) for c in ["open", "high", "low", "close", "volume"]}
    for c in M:
        M[c][di, k] = rth[c].to_numpy(dtype=float)
    inst = np.full((nd, NMIN), -1, dtype=np.int64)
    inst[di, k] = rth["instrument_id"].to_numpy()
    have = ~np.isnan(M["close"])
    n_have = have.sum(1)
    last_k = np.where(have.any(1), NMIN - 1 - np.argmax(have[:, ::-1], 1), -1)
    last_close = M["close"][np.arange(nd), np.maximum(last_k, 0)]
    last_inst = inst[np.arange(nd), np.maximum(last_k, 0)]
    one_inst = np.array([len(set(r[r >= 0])) == 1 for r in inst])
    valid = have[:, 0] & (last_k >= 380) & one_inst & (n_have >= NMIN - 10)
    Cl = pd.DataFrame(M["close"]).ffill(axis=1).to_numpy()
    for c in ["open", "high", "low"]:
        M[c] = np.where(np.isnan(M[c]), Cl, M[c])
    M["close"] = Cl
    M["volume"] = np.nan_to_num(M["volume"])
    prior_close = np.r_[np.nan, last_close[:-1]]
    prior_inst = np.r_[-2, last_inst[:-1]]
    day_inst = inst[:, 0]
    prior_close = np.where(prior_inst == day_inst, prior_close, np.nan)
    v = valid
    out = dict(days=days[v], O=M["open"][v], H=M["high"][v], L=M["low"][v], C=M["close"][v],
               V=M["volume"][v], prior_close=prior_close[v])
    out["n_all_days"], out["n_valid"] = nd, int(v.sum())
    return out


def sigma_lookback(X, n):
    move = np.abs(X["C"] / X["O"][:, :1] - 1)
    at = np.full_like(move, np.nan)
    at[:, 1:] = move[:, :-1]
    cs = np.vstack([np.zeros((1, NMIN)), np.nancumsum(at, 0)])
    sig = np.full_like(at, np.nan)
    sig[n:] = (cs[n:-1] - cs[:-n - 1]) / n
    return sig


def vwap_at(X):
    tp = (X["H"] + X["L"] + X["C"]) / 3
    num, den = np.cumsum(tp * X["V"], 1), np.cumsum(X["V"], 1)
    vw = np.where(den > 0, num / np.where(den > 0, den, 1), X["C"])
    out = np.full_like(vw, np.nan)
    out[:, 1:] = vw[:, :-1]
    return out


def run_paper(X):
    sig = sigma_lookback(X, 14)
    vw = vwap_at(X)
    O, Cc, pc = X["O"], X["C"], X["prior_close"]
    trades = []
    checks = list(range(30, 361, 30))                       # 10:00 ... 15:30
    for d in range(14, len(X["days"])):
        o = O[d, 0]
        hi_base = o if np.isnan(pc[d]) else max(o, pc[d])
        lo_base = o if np.isnan(pc[d]) else min(o, pc[d])
        pos, ent = 0, None
        for k in checks:
            p = Cc[d, k - 1]
            ub, lb, v = hi_base * (1 + sig[d, k]), lo_base * (1 - sig[d, k]), vw[d, k]
            if pos == 1 and p < max(ub, v) or pos == -1 and p > min(lb, v):
                trades.append((d, pos, ent[0], ent[1], k, O[d, k], 0))
                pos = 0
            if pos == 0:
                if p > max(ub, v):
                    pos, ent = 1, (k, O[d, k])
                elif p < min(lb, v):
                    pos, ent = -1, (k, O[d, k])
        if pos:
            trades.append((d, pos, ent[0], ent[1], NMIN, Cc[d, NMIN - 1], 0))
    return trades


def daily(df):
    r = df[(df["mod"] >= 570) & (df["mod"] < 960)]
    g = r.groupby(r["et"].dt.tz_localize(None).dt.normalize())
    return pd.DataFrame({"close": g["close"].last(), "inst": g["instrument_id"].last()})


def run_tt(D, n=9):
    c = D["close"].to_numpy()
    inst = D["inst"].to_numpy()
    wd = pd.DatetimeIndex(D.index).weekday
    sma = pd.Series(c).rolling(n).mean().to_numpy()
    out = []
    for i in range(n, len(c) - 1):
        if wd[i] == 0 and c[i] < sma[i]:
            out.append((i, 1, i + 1, c[i], c[i + 1], int(inst[i + 1] != inst[i])))
    return out


# ================================================================== Part 2: live helpers
def hhmm(k):
    m = 570 + k
    return f"{m // 60:02d}:{m % 60:02d}"


def live_matrix(hist, today, k):
    """P's input matrix as a bot sees it at check k (minute 30 = 10:00 ...).

    hist:  prepared 1-minute bars of earlier days (needs 14+ valid days)
    today: prepared 1-minute bars of today; only bars before minute k are used (bar k-1 = the last finished one)
    Today's row is built exactly as build_matrix builds a row: missing minutes take the last close,
    bars not yet seen are filled with the last known close (the frozen loop never reads them at checks <= k).
    Returns (X with today as the last row, problem text or None).
    """
    X = build_matrix(hist)
    if X["n_valid"] < 14:
        return None, f"only {X['n_valid']} valid history days (need 14)"
    t = today[(today["mod"] >= 570) & (today["mod"] < 570 + k)]
    if t.empty or (t["mod"] == 570).sum() == 0:
        return None, "no 09:30 bar today"
    row = {c: np.full(NMIN, np.nan) for c in ["open", "high", "low", "close", "volume"]}
    kk = (t["mod"] - 570).to_numpy()
    for c in row:
        row[c][kk] = t[c].to_numpy(dtype=float)
    cl = pd.Series(row["close"]).ffill().to_numpy()
    for c in ["open", "high", "low"]:
        row[c] = np.where(np.isnan(row[c]), cl, row[c])
    row["close"] = cl
    row["volume"] = np.nan_to_num(row["volume"])
    # prior close = last close of the previous trading day, valid or not (as build_matrix does)
    r = hist[(hist["mod"] >= 570) & (hist["mod"] < 960)]
    prev_day = r["et"].dt.tz_localize(None).dt.normalize()
    last = r[prev_day == prev_day.max()]
    pc = float(last["close"].iloc[-1]) if len(last) else np.nan
    if len(last) and last["instrument_id"].iloc[-1] != t["instrument_id"].iloc[0]:
        pc = np.nan
    day = pd.Timestamp(t["et"].iloc[0]).tz_localize(None).normalize().to_datetime64()
    X2 = dict(days=np.r_[X["days"], np.array([day], dtype="datetime64[ns]")],
              O=np.vstack([X["O"], row["open"]]), H=np.vstack([X["H"], row["high"]]),
              L=np.vstack([X["L"], row["low"]]), C=np.vstack([X["C"], row["close"]]),
              V=np.vstack([X["V"], row["volume"]]), prior_close=np.r_[X["prior_close"], pc])
    return X2, None


def p_position_at(X, k):
    """What the frozen run_paper holds on the LAST day of X right after check k: +1 long, -1 short, 0 flat."""
    d_last = len(X["days"]) - 1
    pos = 0
    for d, side, ek, _, xk, _, _ in run_paper(X):
        if d == d_last and ek <= k < xk:
            pos = side
    return pos


def p_trades_on(X, d):
    """Frozen P trades on day index d: list of dicts (side, entry_k, entry, exit_k, exit)."""
    return [dict(side=s, entry_k=ek, entry=float(ep), exit_k=xk, exit=float(xp))
            for dd, s, ek, ep, xk, xp, _ in run_paper(X) if dd == d]


def tt_signal_for(D, day, close):
    """Frozen TT rule: would run_tt buy the close of `day` at price `close`? D = daily closes of EARLIER days
    (index = dates, cols close/inst). A dummy next row lets run_tt look at `day` (its loop stops one row
    before the end); the dummy only fills the exit price, which is not used."""
    day = pd.Timestamp(day).normalize()
    inst = int(D["inst"].iloc[-1]) if len(D) else 0
    D2 = pd.concat([D, pd.DataFrame({"close": [close, close], "inst": [inst, inst]},
                                    index=[day, day + pd.Timedelta(days=1)])])
    i_today = len(D2) - 2
    return any(i == i_today for i, *_ in run_tt(D2))
