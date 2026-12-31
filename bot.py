"""
Alpaca PAPER bot: strategies P (long side only) and TT (Turnaround Tuesday) on QQQ. Rules frozen in signals.py.

Runs as two GitHub Actions sessions per weekday (.github/workflows/bot.yml):
  morning    ~09:20-12:31 ET   P checks 10:00 ... 12:30
  afternoon  ~12:35-16:25 ET   P checks 13:00 ... 15:30, then at 15:48 one market-on-close order for
                               P's exit + TT's exit/entry (netted), then reads the fills, then the nightly
                               rule-vs-bot replay on full-market data, the kill-rule check and the report.

  python bot.py status       connection test: account, clock, QQQ position (no orders)
  python bot.py morning      (GitHub runs these)
  python bot.py afternoon
  add --dry to log what it would do without sending orders or saving anything.

Kill rule: KILL_RULE.md. Never used with real money: alpaca.py refuses any non-paper endpoint.
"""
import json
import math
import os
import sys
import time
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

import alpaca as A
import signals as S

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
STATE = RES / "state.json"
ET = S.ET
SYMBOL = "QQQ"
SHARES = 82                 # ~1 MNQ: MNQ = $2 x NQ, and NQ is ~41 x QQQ
SMALL_ACCOUNT = 2000        # side column: same trade with a $2k account (whole shares)
MORNING_CHECKS = [k for k in S.CHECKS if k <= 180]      # 10:00 ... 12:30
AFTERNOON_CHECKS = [k for k in S.CHECKS if k > 180]     # 13:00 ... 15:30
DRY = "--dry" in sys.argv
LOG = []


# ------------------------------------------------------------------ small helpers
def now():
    return datetime.now(ZoneInfo(ET))


def at(day, hhmm):
    return pd.Timestamp(f"{day} {hhmm}", tz=ET)


def log(msg):
    line = f"{now():%H:%M:%S} {msg}"
    LOG.append(line)
    print(line, flush=True)


def notify(text):
    topic = os.environ.get("NTFY_TOPIC")
    if not topic or DRY:
        return
    try:
        req = urllib.request.Request(f"https://ntfy.sh/{topic}", data=text.encode("utf-8"),
                                     headers={"Title": "QQQ paper bot"})
        urllib.request.urlopen(req, timeout=15)
    except Exception as e:
        print("ntfy failed:", e)


def sleep_until(ts):
    while True:
        left = (ts - pd.Timestamp(now())).total_seconds()
        if left <= 0:
            return
        time.sleep(min(left, 60))


def load_state():
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    return dict(paused=dict(P="", TT=""), pos=dict(P=dict(shares=0), TT=dict(shares=0)),
                done={}, missed=[], pending_moc=None, rule_tt=None)


def save_state(st):
    if DRY:
        return
    RES.mkdir(exist_ok=True)
    STATE.write_text(json.dumps(st, indent=1), encoding="utf-8")


def append_csv(name, row):
    if DRY:
        log(f"DRY {name}: {row}")
        return
    RES.mkdir(exist_ok=True)
    p = RES / name
    pd.DataFrame([row]).to_csv(p, mode="a", header=not p.exists(), index=False)


def read_csv(name):
    p = RES / name
    return pd.read_csv(p) if p.exists() else pd.DataFrame()


# ------------------------------------------------------------------ data
def history(today):
    """Earlier days' 1-minute bars, full-market (SIP) feed. Ends at today's midnight, so it's always 15+ min old."""
    h = A.bars(SYMBOL, at(today, "00:00") - pd.Timedelta(days=45), at(today, "00:00"), "sip")
    return S.prepare(h)


def today_bars(today, upto, feed="iex"):
    b = A.bars(SYMBOL, at(today, "09:30"), upto, feed)
    b = b[b.index < upto.tz_convert("UTC")]
    return S.prepare(b) if len(b) else S.prepare(pd.DataFrame(
        columns=["open", "high", "low", "close", "volume", "instrument_id"],
        index=pd.DatetimeIndex([], tz="UTC")))


# ------------------------------------------------------------------ orders + bookkeeping
def send(strategy, side, qty, tif, cid, ref_price):
    """Send one order; return the fill price (None if not filled). DRY: pretend fill at ref_price."""
    if DRY:
        log(f"DRY would send {side} {qty} {SYMBOL} {tif} ({cid})")
        return ref_price
    o = A.submit(SYMBOL, qty, side, tif, cid)
    if tif == "cls":
        append_csv("orders.csv", dict(time_et=f"{now():%Y-%m-%d %H:%M:%S}", client_id=cid, strategy=strategy,
                                      side=side, qty=qty, tif=tif, status=o.get("status"), fill_price="", note="sent"))
        return None
    o = A.wait_fill(cid, 60)
    px = float(o["filled_avg_price"]) if o and o.get("filled_avg_price") else None
    append_csv("orders.csv", dict(time_et=f"{now():%Y-%m-%d %H:%M:%S}", client_id=cid, strategy=strategy, side=side,
                                  qty=qty, tif=tif, status=o.get("status") if o else "?", fill_price=px, note=""))
    if px is None:
        log(f"PROBLEM: {cid} not filled (status {o.get('status') if o else '?'})")
        notify(f"PROBLEM: order {cid} not filled")
    return px


def open_pos(st, strat, shares, price, day, when, note=""):
    st["pos"][strat] = dict(shares=shares, entry=price, entry_date=str(day), entry_time=when, note=note)


def close_pos(st, strat, price, day, when, note=""):
    p = st["pos"][strat]
    e = float(p["entry"])
    n2k = math.floor(SMALL_ACCOUNT / e)
    append_csv("bot_trades.csv", dict(
        strategy=strat, date_in=p["entry_date"], time_in=p["entry_time"], entry=round(e, 4),
        date_out=str(day), time_out=when, exit=round(price, 4), shares=p["shares"],
        pnl_usd=round((price - e) * p["shares"], 2), shares_2k=n2k, pnl_2k_usd=round((price - e) * n2k, 2),
        notes="; ".join(x for x in [p.get("note", ""), note] if x)))
    log(f"{strat} closed: {p['shares']} @ {e:.2f} -> {price:.2f} = {(price - e) * p['shares']:+.0f}$")
    st["pos"][strat] = dict(shares=0)


# ------------------------------------------------------------------ P checks
def p_check(st, today, hist, k):
    t_chk = at(today, S.hhmm(k))
    sleep_until(t_chk + pd.Timedelta(seconds=3))
    late = (pd.Timestamp(now()) - t_chk).total_seconds() > 120
    for _ in range(8):                                   # wait until the bar that just finished has arrived
        tb = today_bars(today, t_chk, "iex")
        if len(tb) and int(tb["mod"].iloc[-1]) == 570 + k - 1:
            break
        time.sleep(3)
    else:
        log(f"P {S.hhmm(k)}: last bar {S.hhmm(k - 1)} not in the data yet; deciding with what's there")
    X, err = S.live_matrix(hist, tb, k)
    if err:
        log(f"P {S.hhmm(k)}: no decision ({err}); position kept")
        return
    target = S.p_position_at(X, k)
    cur = st["pos"]["P"]["shares"]
    want = SHARES if target == 1 else 0
    if want > cur and st["paused"]["P"]:
        log(f"P {S.hhmm(k)}: rule says long but P is PAUSED ({st['paused']['P']}); no entry")
        want = cur
    px_ref = float(tb["close"].iloc[-1])
    msg = f"P {S.hhmm(k)}: rule {'long' if target == 1 else 'short (not traded)' if target == -1 else 'flat'}"
    if want == cur:
        log(msg + f", holding {cur}" + (" (LATE check)" if late else ""))
        return
    side = "buy" if want > cur else "sell"
    cid = f"P-{today}-{S.hhmm(k).replace(':', '')}-{side}"
    px = send("P", side, abs(want - cur), "day", cid, px_ref)
    note = "late" if late else ""
    if px is None:
        return
    if side == "buy":
        open_pos(st, "P", want, px, today, S.hhmm(k), note)
        log(msg + f" -> BUY {want} @ {px:.2f}" + (" (LATE)" if late else ""))
        notify(f"P long {want} QQQ @ {px:.2f} ({S.hhmm(k)})")
    else:
        close_pos(st, "P", px, today, S.hhmm(k), note)
        notify(f"P exit @ {px:.2f} ({S.hhmm(k)})")
    save_state(st)


# ------------------------------------------------------------------ market-on-close batch (P exit + TT)
def moc_batch(st, today, hist, close_hhmm):
    decide = at(today, close_hhmm) - pd.Timedelta(minutes=12)          # 15:48 on a normal day
    sleep_until(decide + pd.Timedelta(seconds=5))
    if pd.Timestamp(now()) > at(today, close_hhmm) - pd.Timedelta(minutes=10, seconds=30):
        log("PROBLEM: too late for a market-on-close order (cutoff 10 min before the close)")
        if st["pos"]["P"]["shares"]:
            px = send("P", "sell", st["pos"]["P"]["shares"], "day", f"P-{today}-late-sell", None)
            if px:
                close_pos(st, "P", px, today, "late market", "MOC cutoff missed")
        notify("PROBLEM: missed the market-on-close cutoff; TT not handled today")
        save_state(st)
        return
    tb = today_bars(today, decide.floor("min"), "iex")
    px_now = float(tb["close"].iloc[-1]) if len(tb) else float(hist["close"].iloc[-1])
    legs = []
    if st["pos"]["P"]["shares"]:
        legs.append(dict(strategy="P", side="sell", shares=st["pos"]["P"]["shares"]))
    if st["pos"]["TT"]["shares"] and st["pos"]["TT"]["entry_date"] != str(today):
        legs.append(dict(strategy="TT", side="sell", shares=st["pos"]["TT"]["shares"]))
    if pd.Timestamp(today).weekday() == 0:
        D = S.daily(hist)
        sig = len(D) >= 9 and S.tt_signal_for(D, pd.Timestamp(today), px_now)
        sma = (D["close"].iloc[-8:].sum() + px_now) / 9 if len(D) >= 8 else float("nan")
        log(f"TT Monday: price at {decide:%H:%M} {px_now:.2f} vs 9-day average {sma:.2f} -> "
            f"{'BUY at the close' if sig else 'no trade'}")
        if sig and st["paused"]["TT"]:
            log(f"TT is PAUSED ({st['paused']['TT']}); no entry")
        elif sig:
            legs.append(dict(strategy="TT", side="buy", shares=SHARES))
    net = sum(l["shares"] * (1 if l["side"] == "buy" else -1) for l in legs)
    cid = None
    if net:
        cid = f"MOC-{today}"
        # 2026-12-10: Alpaca PAPER let the real market-on-close order expire unfilled (TT 12-07). The decision above
        # is still taken at 15:48 like the backtest; the order itself goes out as a plain market order ~40 s before
        # the close, which fills at about the closing price.
        if not DRY:
            sleep_until(at(today, close_hhmm) - pd.Timedelta(seconds=40))
        send("MOC", "buy" if net > 0 else "sell", abs(net), "day", cid, px_now)
    desc = ", ".join("%s %s %d" % (l["strategy"], l["side"], l["shares"]) for l in legs) or "nothing"
    tail = (" -> one MOC %s %d" % ("buy" if net > 0 else "sell", abs(net))) if net else (" (net 0, no order)" if legs else "")
    log("Close batch: " + desc + tail)
    st["pending_moc"] = dict(date=str(today), cid=cid, legs=legs, price_at_decision=px_now) if legs else None
    save_state(st)


def settle_moc(st):
    """Book the market-on-close legs at the closing fill. Netted legs with no order: priced at the
    full-market 15:59 bar close (needs SIP, so call after close + 16 min)."""
    pm = st.get("pending_moc")
    if not pm:
        return
    day = pm["date"]
    px = None
    if pm["cid"] and not DRY:
        o = A.wait_fill(pm["cid"], 180)
        if o and o.get("filled_avg_price"):
            px = float(o["filled_avg_price"])
        append_csv("orders.csv", dict(time_et=f"{now():%Y-%m-%d %H:%M:%S}", client_id=pm["cid"], strategy="MOC",
                                      side="", qty="", tif="cls", status=o.get("status") if o else "?",
                                      fill_price=px, note="close fill"))
    note = ""
    if px is None and pm["cid"] and not DRY:
        # The real order did not fill: never book a position that the broker does not hold.
        log("PROBLEM: close order has no fill; positions left as they were (check the broker by hand)")
        notify("PROBLEM: close order has no fill; nothing booked")
        st["pending_moc"] = None
        save_state(st)
        return
    if px is None:
        tb = A.bars(SYMBOL, at(day, "09:30"), at(day, "16:00"), "sip")
        px = float(tb["close"].iloc[-1]) if len(tb) else pm["price_at_decision"]
        note = "netted at close, priced at last full-market bar" if not pm["cid"] else "MOC fill missing!"
        if pm["cid"] and not DRY:
            log("PROBLEM: market-on-close order has no fill")
            notify("PROBLEM: market-on-close order has no fill")
    for l in pm["legs"]:
        if l["side"] == "sell":
            close_pos(st, l["strategy"], px, day, "close", note)
        else:
            open_pos(st, l["strategy"], l["shares"], px, day, "close", note)
            log(f"TT bought {l['shares']} @ {px:.2f} at the close")
    st["pending_moc"] = None
    save_state(st)


# ------------------------------------------------------------------ nightly: rule vs bot, kill rule, report
def replay(st, today, hist, close_hhmm="16:00"):
    """Run the frozen rules on today's full-market (SIP) bars and compare with what the bot did."""
    tb = today_bars(today, at(today, close_hhmm), "sip")      # half days: 16:00 is still ahead, Alpaca answers 403
    full = S.prepare(pd.concat([hist.drop(columns=["et", "mod"]), tb.drop(columns=["et", "mod"])]))
    X = S.build_matrix(full)
    days = [str(pd.Timestamp(d).date()) for d in X["days"]]
    bt = read_csv("bot_trades.csv")
    mine = bt[(bt["strategy"] == "P") & (bt["date_in"] == str(today))] if len(bt) else pd.DataFrame()
    bot_desc = sorted(f"{r.time_in}->{r.time_out}" for r in mine.itertuples())
    bot_pnl = float(mine["pnl_usd"].sum()) if len(mine) else 0.0
    if str(today) in days:
        d = days.index(str(today))
        rule = [t for t in S.p_trades_on(X, d) if t["side"] == 1]
        note = ""
    else:
        rule, note = [], "not a valid backtest day (half day or missing bars): rules don't trade it"
    ex = lambda t: "close" if t["exit_k"] == S.NMIN else S.hhmm(t["exit_k"])
    rule_desc = sorted(f"{S.hhmm(t['entry_k'])}->{ex(t)}" for t in rule)
    rule_pnl = sum((t["exit"] - t["entry"]) * SHARES for t in rule)
    if rule or len(mine):
        append_csv("rule_vs_bot.csv", dict(date=str(today), strategy="P", rule=" ".join(rule_desc) or "none",
                                           bot=" ".join(bot_desc) or "none", match=rule_desc == bot_desc,
                                           rule_pnl_usd=round(rule_pnl, 2), bot_pnl_usd=round(bot_pnl, 2),
                                           diff_usd=round(bot_pnl - rule_pnl, 2), note=note))
        log(f"Replay P: rules {rule_desc or 'none'} ({rule_pnl:+.0f}$), bot {bot_desc or 'none'} ({bot_pnl:+.0f}$)")
    # TT: rule decision with the real close; rule trade closes on the next trading day's close
    D = S.daily(full)
    D = D[D.index <= pd.Timestamp(today)]
    if len(D) and str(D.index[-1].date()) == str(today):
        c_today = float(D["close"].iloc[-1])
        rt = st.get("rule_tt")
        if rt and rt["entry_date"] != str(today):
            tt_rows = bt[(bt["strategy"] == "TT") & (bt["date_out"] == str(today))] if len(bt) else pd.DataFrame()
            b_pnl = float(tt_rows["pnl_usd"].sum()) if len(tt_rows) else 0.0
            r_pnl = (c_today - rt["entry"]) * SHARES
            append_csv("rule_vs_bot.csv", dict(date=str(today), strategy="TT", rule=f"exit {c_today:.2f}",
                                               bot=f"exit {tt_rows['exit'].iloc[0]:.2f}" if len(tt_rows) else "none",
                                               match=bool(len(tt_rows)), rule_pnl_usd=round(r_pnl, 2),
                                               bot_pnl_usd=round(b_pnl, 2), diff_usd=round(b_pnl - r_pnl, 2), note=""))
            st["rule_tt"] = None
        if pd.Timestamp(today).weekday() == 0:
            rule_sig = S.tt_signal_for(D.iloc[:-1], pd.Timestamp(today), c_today)
            bot_in = st["pos"]["TT"]["shares"] > 0 and st["pos"]["TT"].get("entry_date") == str(today)
            if rule_sig:
                st["rule_tt"] = dict(entry_date=str(today), entry=c_today)
            if rule_sig or bot_in:
                append_csv("rule_vs_bot.csv", dict(
                    date=str(today), strategy="TT", rule=f"buy {c_today:.2f}" if rule_sig else "no trade",
                    bot=f"buy {st['pos']['TT']['entry']:.2f}" if bot_in else "no trade", match=rule_sig == bot_in,
                    rule_pnl_usd="", bot_pnl_usd="", diff_usd="",
                    note="" if rule_sig == bot_in else "decision at 15:48 differed from the real close (expected ~5% of Mondays)"))
    save_state(st)


def max_dd(x):
    eq = np.cumsum(x)
    return float((np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max()) if len(x) else 0.0


def kill_check(st, today, price):
    lim = json.loads((HERE / "kill_limits.json").read_text(encoding="utf-8"))
    bt, rv = read_csv("bot_trades.csv"), read_csv("rule_vs_bot.csv")
    out = {}
    for strat, key in [("P", "P_long"), ("TT", "TT")]:
        pnl = bt[bt["strategy"] == strat]["pnl_usd"].to_numpy(float) if len(bt) else np.array([])
        dd = max_dd(pnl)
        frac = lim[key].get("stop_frac", lim["kill_multiple"] * lim[key]["worst_dd_frac"])
        limit = frac * SHARES * price
        warn = lim[key].get("warn_frac", frac) * SHARES * price
        recent = rv[rv["strategy"] == strat].tail(20) if len(rv) else pd.DataFrame()
        bad = int((~recent["match"].astype(bool)).sum()) if len(recent) else 0
        out[strat] = dict(dd=dd, limit=limit, mismatches_last20=bad)
        reason = ""
        if dd > limit:
            reason = f"drawdown {dd:,.0f}$ > kill limit {limit:,.0f}$ (worse than 99% of normal years)"
        elif bad > 3 and strat == "P":
            reason = f"{bad} of the last 20 rule-vs-bot rows don't match (data or bug)"
        if warn < dd <= limit and strat not in st.setdefault("dd_warned", {}):
            st["dd_warned"][strat] = str(today)
            log(f"DRAWDOWN WARNING: {strat} down {dd:,.0f}$ (warning {warn:,.0f}$, kill {limit:,.0f}$): look at it by hand")
            notify(f"DRAWDOWN WARNING: {strat} down {dd:,.0f}$ (warning {warn:,.0f}$, kill {limit:,.0f}$)")
        if reason and not st["paused"][strat]:
            st["paused"][strat] = f"{today}: {reason}"
            log(f"KILL RULE: {strat} paused: {reason}")
            notify(f"KILL RULE: {strat} paused: {reason}")
    recent_missed = [d for d in st.get("missed", []) if d >= str(pd.Timestamp(today) - pd.Timedelta(days=14))]
    if len(recent_missed) >= 3:
        for s in ("P", "TT"):
            if not st["paused"][s]:
                st["paused"][s] = f"{today}: {len(recent_missed)} sessions missed in 2 weeks"
        log("KILL RULE: 3+ missed sessions in 2 weeks -> all paused")
        notify("KILL RULE: 3+ missed sessions in 2 weeks -> all paused")
    save_state(st)
    return out


def report(st, today, price, kc):
    bt, rv = read_csv("bot_trades.csv"), read_csv("rule_vs_bot.csv")
    L = [f"# QQQ paper bot (Alpaca paper, fake money): P long-only + TT", "",
         f"Updated {now():%Y-%m-%d %H:%M} New York. Size {SHARES} QQQ shares per trade (~1 MNQ). "
         f"Side column: same trade with a ${SMALL_ACCOUNT:,} account (whole shares).", "",
         "| | P (long only) | TT |", "|---|---|---|"]
    def col(strat, f):
        t = bt[bt["strategy"] == strat] if len(bt) else pd.DataFrame()
        return f(t) if len(t) else "-"
    pf = lambda x: (x[x > 0].sum() / -x[x < 0].sum()) if (x < 0).any() else float("inf")
    rows = [("Closed trades", lambda t: str(len(t))),
            ("Win %", lambda t: f"{100 * (t['pnl_usd'] > 0).mean():.0f}"),
            ("Profit factor", lambda t: f"{pf(t['pnl_usd'].to_numpy(float)):.2f}"),
            ("Net $ (82 shares)", lambda t: f"{t['pnl_usd'].sum():+,.0f}"),
            (f"Net $ (${SMALL_ACCOUNT:,} account)", lambda t: f"{t['pnl_2k_usd'].sum():+,.0f}")]
    for name, f in rows:
        L.append(f"| {name} | {col('P', f)} | {col('TT', f)} |")
    L.append(f"| Worst drop / kill limit | {kc['P']['dd']:,.0f} / {kc['P']['limit']:,.0f} | "
             f"{kc['TT']['dd']:,.0f} / {kc['TT']['limit']:,.0f} |")
    for s in ("P", "TT"):
        r = rv[rv["strategy"] == s] if len(rv) else pd.DataFrame()
        kc[s]["match"] = f"{int(r['match'].astype(bool).sum())}/{len(r)}" if len(r) else "-"
        diffs = pd.to_numeric(r["diff_usd"], errors="coerce").dropna() if len(r) else pd.Series(dtype=float)
        kc[s]["slip"] = f"{diffs.mean():+.1f}" if len(diffs) else "-"
    L.append(f"| Bot matched the rules (days) | {kc['P']['match']} | {kc['TT']['match']} |")
    L.append(f"| Avg $ bot minus rules (fills) | {kc['P']['slip']} | {kc['TT']['slip']} |")
    L.append(f"| Paused? | {st['paused']['P'] or 'no'} | {st['paused']['TT'] or 'no'} |")
    L.append(f"| Open now | {st['pos']['P']['shares']} | {st['pos']['TT']['shares']} |")
    L += ["", "Backtest for reference (training 2015-2025-10, 1 MNQ): P longs PF 1.44; TT PF 1.79 "
          "(TT holdout PF 1.23 on 25 trades). Fewer than ~100 trades can't tell edge from luck.", ""]
    if len(bt):
        L += ["## Last 10 trades", "", "| Strategy | In | Out | Entry | Exit | $ | $ ($2k acct) | Notes |",
              "|---|---|---|---|---|---|---|---|"]
        for r in bt.tail(10).itertuples():
            L.append(f"| {r.strategy} | {r.date_in} {r.time_in} | {r.date_out} {r.time_out} | {r.entry:.2f} | "
                     f"{r.exit:.2f} | {r.pnl_usd:+,.0f} | {r.pnl_2k_usd:+,.0f} | {'' if pd.isna(r.notes) else r.notes} |")
    L += ["", "## Last run", ""] + [f"- {s}" for s in LOG[-60:]]
    if not DRY:
        (RES / "REPORT.md").write_text("\n".join(L) + "\n", encoding="utf-8")


# ------------------------------------------------------------------ sessions
def reconcile(st):
    if DRY:
        return True
    have = A.position_qty(SYMBOL)
    want = st["pos"]["P"]["shares"] + st["pos"]["TT"]["shares"]
    if have != want:
        msg = f"PROBLEM: Alpaca holds {have} QQQ but the bot's books say {want}. All paused; check by hand."
        log(msg)
        notify(msg)
        for s in ("P", "TT"):
            st["paused"][s] = st["paused"][s] or "position mismatch with the broker"
        save_state(st)
        return False
    return True


def note_missed(st, today):
    """If the previous trading day's sessions didn't both finish, remember it (kill rule counts them)."""
    days = A.trading_days(pd.Timestamp(today) - pd.Timedelta(days=10), pd.Timestamp(today) - pd.Timedelta(days=1))
    if not days or not st.get("done"):
        return
    prev = days[-1]
    for s in ("morning", "afternoon"):
        if st["done"].get(s, "") < prev and prev not in st["missed"]:
            st["missed"].append(prev)
            log(f"PROBLEM: the {s} session of {prev} did not finish")
            notify(f"PROBLEM: the {s} session of {prev} did not finish")


def session(name):
    today = now().date()
    hours = A.calendar(today)
    if not hours:
        log(f"{today}: market closed. Nothing to do.")
        return
    open_t, close_t = hours
    st = load_state()
    if st["done"].get(name) == str(today):
        log(f"{name} session already done today (duplicate start). Exit.")
        return
    if name == "morning" and pd.Timestamp(now()) > at(today, "12:31"):
        log("Morning session started after 12:31; leaving it to the afternoon session.")
        return
    log(f"{name} session {today} (market {open_t}-{close_t}){' DRY RUN' if DRY else ''}")
    if st.get("pending_moc") and st["pending_moc"]["date"] < str(today):
        settle_moc(st)                                       # yesterday's job died before booking the close
    if name == "morning":
        note_missed(st, today)
    if not reconcile(st):
        st["done"][name] = str(today)
        save_state(st)
        return
    hist = history(today)
    half_day = close_t != "16:00"
    if half_day:
        log(f"Half day (close {close_t}): P doesn't trade half days (as in the backtest).")
        if name == "morning" and st["pos"]["TT"]["shares"]:
            send("MOC", "sell", st["pos"]["TT"]["shares"], "cls", f"MOC-{today}", None)
            st["pending_moc"] = dict(date=str(today), cid=f"MOC-{today}",
                                     legs=[dict(strategy="TT", side="sell", shares=st["pos"]["TT"]["shares"])],
                                     price_at_decision=float(hist["close"].iloc[-1]))
        if name == "afternoon":
            sleep_until(at(today, close_t) + pd.Timedelta(minutes=17))
            settle_moc(st)
            if pd.Timestamp(today).weekday() == 0:
                log("Half-day Monday: TT skipped (its close-order cutoff can't be reached reliably). Rare.")
    else:
        checks = MORNING_CHECKS if name == "morning" else AFTERNOON_CHECKS
        for i, k in enumerate(checks):
            nxt = checks[i + 1] if i + 1 < len(checks) else None
            if nxt and pd.Timestamp(now()) >= at(today, S.hhmm(nxt)):
                log(f"P {S.hhmm(k)}: skipped (job started late)")
                continue
            p_check(st, today, hist, k)
        if name == "afternoon":
            moc_batch(st, today, hist, close_t)
            sleep_until(at(today, close_t) + pd.Timedelta(minutes=17))   # SIP data must be 15+ min old
            settle_moc(st)
    if name == "afternoon":
        price = float(today_bars(today, at(today, close_t), "sip")["close"].iloc[-1])
        replay(st, today, hist, close_t)
        kc = kill_check(st, today, price)
        report(st, today, price, kc)
        bt = read_csv("bot_trades.csv")
        tday = bt[bt["date_out"] == str(today)] if len(bt) else pd.DataFrame()
        notify(f"{today}: " + (", ".join(f"{r.strategy} {r.pnl_usd:+.0f}$" for r in tday.itertuples()) or "no closed trade")
               + f". Open: P {st['pos']['P']['shares']}, TT {st['pos']['TT']['shares']}.")
    st["done"][name] = str(today)
    save_state(st)


def status():
    a = A.account()
    c = A.get("/v2/clock")
    print(f"Alpaca PAPER account {a['account_number']}: status {a['status']}, equity ${float(a['equity']):,.2f}, "
          f"buying power ${float(a['buying_power']):,.2f}")
    print(f"Market open now: {c['is_open']} (next open {c['next_open']}, next close {c['next_close']})")
    print(f"QQQ position: {A.position_qty(SYMBOL)} shares")
    b = A.bars(SYMBOL, pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=5), pd.Timestamp.now(tz="UTC") - pd.Timedelta(minutes=16), "sip")
    print(f"Market data OK: {len(b)} QQQ 1-minute bars in the last 5 days, last close {b['close'].iloc[-1]:.2f}" if len(b)
          else "Market data: no bars returned (check the data permissions)")
    st = load_state()
    print("Bot books:", json.dumps(st["pos"]), "paused:", json.dumps(st["paused"]))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    cmd = args[0] if args else "status"
    try:
        if cmd == "status":
            status()
        elif cmd in ("morning", "afternoon"):
            session(cmd)
        else:
            raise SystemExit("usage: python bot.py status|morning|afternoon [--dry]")
    except Exception as e:
        log(f"CRASH: {type(e).__name__}: {e}")
        notify(f"Bot CRASH ({cmd}): {type(e).__name__}: {e}")
        raise
    finally:
        if LOG and not DRY:
            RES.mkdir(exist_ok=True)
            (RES / "last_run.md").write_text("\n".join(LOG) + "\n", encoding="utf-8")
            with open(RES / "run_log.md", "a", encoding="utf-8") as f:
                f.write(f"\n## {now():%Y-%m-%d} {cmd}\n" + "\n".join(LOG) + "\n")


if __name__ == "__main__":
    sys.exit(main())
