"""Discord-clone paper bot: trades the FROZEN best-partial rule (clone_signals.py) with 0DTE QQQ options
on the Alpaca PAPER account (fake money). Only touches QQQ *option* positions, never the P/TT bot's QQQ shares.

  python clone_bot.py status                 connection + options check, no orders
  python clone_bot.py live                   run until 16:00 NY (or ~5h40m, GitHub's job limit), 1-min polling
  python clone_bot.py replay 2026-12-03 [end] signals + simulated exits on SIP bars, no orders (PC or cloud)

Writes results_clone/: signals.csv (every BROAD signal bar, traded or why not), fills.csv (paper fills), run_log.md.
"""
import csv
import os
import subprocess
import sys
import time
from datetime import timedelta
from pathlib import Path

import pandas as pd

import alpaca
import clone_signals as cs

NY = "America/New_York"
HERE = Path(__file__).resolve().parent
OUT = HERE / "results_clone"
QTY = 2                               # contracts per trade (bot #2 posts 2)
LAST_ENTRY = "15:30"
FLAT_BY = "15:50"
RUN_BUDGET = timedelta(hours=5, minutes=40)   # GitHub job limit is 6h
SIG_COLS = ["date", "bar_start", "bar_close", "dir", "right", "size", "extreme", "minute", "close", "atr",
            "rule", "action", "note", "feed"]
FILL_COLS = ["date", "signal_bar", "right", "symbol", "qty", "entry_time", "entry_fill", "exit_time", "exit_fill",
             "pnl_usd", "pnl_pct", "exit_reason", "qqq_at_signal", "qqq_at_exit", "hold_s"]


def now():
    return pd.Timestamp.now(tz=NY)


def log(msg):
    line = f"{now():%Y-%m-%d %H:%M:%S} {msg}"
    print(line, flush=True)
    OUT.mkdir(exist_ok=True)
    with open(OUT / "run_log.md", "a", encoding="utf-8") as f:
        f.write(line + "  \n")


def append(name, cols, row):
    OUT.mkdir(exist_ok=True)
    p = OUT / name
    new = not p.exists()
    with open(p, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        if new:
            w.writeheader()
        w.writerow({k: row.get(k, "") for k in cols})


def save_to_github(msg):
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    try:
        for cmd in (["git", "config", "user.name", "paper-bot"],
                    ["git", "config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com"],
                    ["git", "add", "results_clone"]):
            subprocess.run(cmd, cwd=HERE, check=False, capture_output=True)
        if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=HERE).returncode != 0:
            subprocess.run(["git", "commit", "-m", msg], cwd=HERE, check=False, capture_output=True)
            for _ in range(3):
                subprocess.run(["git", "pull", "--rebase", "-X", "theirs"], cwd=HERE, capture_output=True)
                if subprocess.run(["git", "push"], cwd=HERE, capture_output=True).returncode == 0:
                    break
                time.sleep(5)
    except Exception as e:  # never let a save problem stop trading
        print("save failed:", e)


# ------------------------------------------------------------------ market data / options
def today_bars(feed="iex"):
    d = now().normalize()
    return alpaca.bars("QQQ", d + pd.Timedelta(hours=9, minutes=25), now(), feed).tz_convert(NY)


def last_price():
    j = alpaca.get("/v2/stocks/QQQ/trades/latest", base=alpaca.DATA, feed="iex") or {}
    return float(j["trade"]["p"])


def pick_contract(right, px):
    """Nearest-to-the-money QQQ option of the next expiry after today (1DTE: what bots #1-#3 trade, 98%+ of fills)."""
    d = now().date()
    j = alpaca.get("/v2/options/contracts", underlying_symbols="QQQ", type=right.lower(),
                   expiration_date_gte=str(d + timedelta(days=1)), expiration_date_lte=str(d + timedelta(days=7)),
                   strike_price_gte=str(round(px - 5)), strike_price_lte=str(round(px + 5)), limit=200) or {}
    cs_ = [c for c in (j.get("option_contracts") or []) if c.get("tradable")]
    if not cs_:
        return None
    exp = min(c["expiration_date"] for c in cs_)
    cs_ = [c for c in cs_ if c["expiration_date"] == exp]
    return min(cs_, key=lambda c: abs(float(c["strike_price"]) - px))["symbol"]


def option_positions():
    rows = alpaca.get("/v2/positions") or []
    return [p for p in rows if p.get("asset_class") == "us_option" and p["symbol"].startswith("QQQ")]


def send(symbol, qty, side, tag):
    cid = f"clone-{tag}-{int(time.time())}"
    body = dict(symbol=symbol, qty=str(qty), side=side, type="market", time_in_force="day", client_order_id=cid)
    r = alpaca._req("POST", alpaca.TRADE + "/v2/orders", json=body)
    if r.status_code >= 400:
        raise RuntimeError(f"order rejected {r.status_code}: {r.text[:200]}")
    o = alpaca.wait_fill(cid, timeout=45)
    px = float(o["filled_avg_price"]) if o and o.get("filled_avg_price") else None
    return o, px


# ------------------------------------------------------------------ replay (no orders)
def simulate(day_bars):
    """Signals + simulated trades on historical bars (exits checked on 1-min highs/lows, stop first)."""
    s = cs.signals(day_bars)
    trades, busy_until = [], None
    for t, r in s.iterrows():
        close_t = t + pd.Timedelta(minutes=1)
        if not r.broad:
            continue
        action = "signal_only"
        if r.trade:
            action = "busy" if busy_until is not None and close_t < busy_until else "enter"
        s.loc[t, "action"] = action
        if action != "enter":
            continue
        d, p0, atr = r.dir, r.close, r.atr
        tp, sl = p0 + d * cs.TP_USD, p0 - d * cs.SL_ATR * atr
        fut = day_bars.loc[close_t: close_t + pd.Timedelta(minutes=cs.TIME_STOP_MIN - 1)]
        exit_t, exit_px, why = None, None, "time"
        for ft, fb in fut.iterrows():
            hit_sl = fb.low <= sl if d > 0 else fb.high >= sl
            hit_tp = fb.high >= tp if d > 0 else fb.low <= tp
            if hit_sl:
                exit_t, exit_px, why = ft + pd.Timedelta(seconds=30), sl, "stop"
                break
            if hit_tp:
                exit_t, exit_px, why = ft + pd.Timedelta(seconds=30), tp, "target"
                break
        if exit_t is None and len(fut):
            exit_t, exit_px = fut.index[-1] + pd.Timedelta(minutes=1), fut.close.iloc[-1]
        if exit_t is None:
            continue
        busy_until = exit_t
        trades.append(dict(signal_bar=t, entry_time=close_t, right="CALL" if d > 0 else "PUT", exit_time=exit_t,
                           qqq_at_signal=p0, qqq_at_exit=exit_px, move=d * (exit_px - p0), exit_reason=why))
    return s, pd.DataFrame(trades)


# ------------------------------------------------------------------ live loop
def allowed_runner():
    """runner.txt says who may trade: 'github' (default) or 'pc'. Stops two runners doubling up."""
    p = HERE / "runner.txt"
    want = p.read_text(encoding="utf-8").strip().lower() if p.exists() else "github"
    me = "github" if os.environ.get("GITHUB_ACTIONS") == "true" else "pc"
    return want == me, want, me


def live():
    ok, want, me = allowed_runner()
    if not ok:
        log(f"runner.txt says '{want}', this is '{me}': not running.")
        return
    start = now()
    close_t = start.normalize() + pd.Timedelta(hours=16)
    on_github = os.environ.get("GITHUB_ACTIONS") == "true"
    end = min(start + RUN_BUDGET, close_t) if on_github else close_t   # PC: no 6-hour job limit
    cal = alpaca.calendar(start.date())
    if not cal:
        log("Market closed today; nothing to do.")
        return
    if start >= close_t:
        log("After the close; nothing to do.")
        return
    # leftover option position from an earlier run -> close it (we can't know its stop/target any more)
    for p in option_positions():
        o, px = send(p["symbol"], abs(int(float(p["qty"]))), "sell" if float(p["qty"]) > 0 else "buy", "handover")
        log(f"Closed leftover {p['symbol']} at {px}")
    log(f"Clone bot live (rule v3, IEX). Runs until {end:%H:%M} NY. Rule: close crosses IEX session VWAP, first {cs.TRADE_MAX_MINUTE} min.")
    open_at = start.normalize() + pd.Timedelta(hours=9, minutes=30)
    while now() < open_at - pd.Timedelta(seconds=5):
        time.sleep(min(30, max(1, (open_at - now()).total_seconds())))
    pos = None
    done_bars = set()
    last_save = now()
    last_entry = start.normalize() + pd.Timedelta(hours=int(LAST_ENTRY[:2]), minutes=int(LAST_ENTRY[3:]))
    flat_by = start.normalize() + pd.Timedelta(hours=int(FLAT_BY[:2]), minutes=int(FLAT_BY[3:]))
    entry_stop = min(last_entry, end - pd.Timedelta(minutes=cs.TIME_STOP_MIN + 3))
    while now() < end:
        t = now()
        # -------- manage an open position every ~3 s
        if pos is not None:
            try:
                px = last_price()
            except Exception as e:
                px = None
                log(f"price error {e}")
            why = None
            if px is not None:
                mv = pos["dir"] * (px - pos["p0"])
                if mv >= cs.TP_USD:
                    why = "target"
                elif mv <= -cs.SL_ATR * pos["atr"]:
                    why = "stop"
            if why is None and t >= pos["entry_time"] + pd.Timedelta(minutes=cs.TIME_STOP_MIN):
                why = "time"
            if why is None and (t >= flat_by or t >= end - pd.Timedelta(minutes=2)):
                why = "flat_eod"
            if why:
                try:
                    o, fill = send(pos["symbol"], QTY, "sell", "exit")
                except Exception as e:
                    log(f"EXIT ORDER FAILED {pos['symbol']}: {e}")
                    time.sleep(5)
                    continue
                pnl = (fill - pos["fill"]) * 100 * QTY if fill and pos["fill"] else ""
                row = dict(date=str(t.date()), signal_bar=f"{pos['bar']:%H:%M}", right=pos["right"],
                           symbol=pos["symbol"], qty=QTY, entry_time=f"{pos['entry_time']:%H:%M:%S}",
                           entry_fill=pos["fill"], exit_time=f"{now():%H:%M:%S}", exit_fill=fill, pnl_usd=pnl,
                           pnl_pct=round((fill / pos["fill"] - 1) * 100, 2) if fill and pos["fill"] else "",
                           exit_reason=why, qqq_at_signal=pos["p0"], qqq_at_exit=px,
                           hold_s=int((now() - pos["entry_time"]).total_seconds()))
                append("fills.csv", FILL_COLS, row)
                log(f"EXIT {pos['right']} {pos['symbol']} {why} fill {fill} pnl {pnl}")
                pos = None
        # -------- new closed bar (2-12 s after each minute)
        bar_start = t.floor("min") - pd.Timedelta(minutes=1)
        if t.second >= 2 and bar_start not in done_bars and bar_start >= open_at and t <= close_t:
            try:
                bars = today_bars("iex")
            except Exception as e:
                bars = None
                log(f"bars error {e}")
            if bars is not None and bar_start in bars.index:
                done_bars.add(bar_start)
                s = cs.signals(bars)
                if bar_start in s.index:
                    r = s.loc[bar_start]
                    if r.broad:
                        right = "CALL" if r.dir > 0 else "PUT"
                        action, note = "signal_only", ""
                        if r.trade:
                            if pos is not None:
                                action, note = "skipped", "already in a trade"
                            elif t >= entry_stop:
                                action, note = "skipped", "too late in this run"
                            elif (t - (bar_start + pd.Timedelta(minutes=1))).total_seconds() > 30:
                                action, note = "skipped", "bar arrived late"
                            else:
                                action = "enter"
                        if action == "enter":
                            try:
                                sym = pick_contract(right, float(r.close))
                                if not sym:
                                    raise RuntimeError("no contract found")
                                o, fill = send(sym, QTY, "buy", "entry")
                                if fill is None:
                                    raise RuntimeError(f"not filled ({o.get('status') if o else 'no order'})")
                                pos = dict(symbol=sym, dir=int(r.dir), right=right, p0=float(r.close), atr=float(r.atr),
                                           bar=bar_start, entry_time=now(), fill=fill)
                                note = f"{sym} @ {fill}"
                                log(f"ENTER {right} {sym} fill {fill} (bar {bar_start:%H:%M}, size {r['size']}, QQQ {r.close})")
                            except Exception as e:
                                action, note = "error", str(e)[:150]
                                log(f"ENTRY FAILED: {e}")
                        append("signals.csv", SIG_COLS, dict(
                            date=str(t.date()), bar_start=f"{bar_start:%H:%M}", bar_close=f"{bar_start + pd.Timedelta(minutes=1):%H:%M}",
                            dir=int(r.dir), right=right, size=r["size"], extreme=r.extreme, minute=int(r.minute),
                            close=r.close, atr=r.atr, rule="trade" if r.trade else "broad", action=action, note=note, feed="iex"))
            elif t.second > 20:
                done_bars.add(bar_start)       # give up on this bar (no IEX trades that minute)
        if (now() - last_save) > pd.Timedelta(minutes=30):
            save_to_github(f"Clone bot {now():%Y-%m-%d %H:%M}")
            last_save = now()
        time.sleep(3)
    if pos is not None:
        o, fill = send(pos["symbol"], QTY, "sell", "exit")
        log(f"EXIT at run end {pos['symbol']} fill {fill}")
    log("Run finished.")
    save_to_github(f"Clone bot end {now():%Y-%m-%d %H:%M}")


def status():
    acc = alpaca.account()
    print("account:", acc["status"], "equity", acc["equity"], "options level", acc.get("options_trading_level"))
    px = last_price()
    print("QQQ last (IEX):", px)
    print("0DTE-ish picks:", pick_contract("CALL", px), pick_contract("PUT", px))
    print("open QQQ option positions:", [p["symbol"] for p in option_positions()])
    if now() > now().normalize() + pd.Timedelta(hours=9, minutes=31):
        print("today's IEX bars so far:", len(today_bars("iex")))
    else:
        print("before the open: no bars yet today")


def replay(d0, d1=None):
    d1 = d1 or d0
    days = alpaca.trading_days(d0, d1)
    allsig, alltr = [], []
    for d in days:
        s0 = pd.Timestamp(d, tz=NY)
        b = alpaca.bars("QQQ", s0 + pd.Timedelta(hours=9, minutes=25), s0 + pd.Timedelta(hours=16), "iex").tz_convert(NY)
        s, tr = simulate(b)
        s = s[s.broad].copy()
        s["date"] = d
        allsig.append(s)
        tr["date"] = d
        alltr.append(tr)
        print(f"{d}: broad signals {len(s)}, trade-rule signals {int(s.trade.sum())}, simulated trades {len(tr)}")
    OUT.mkdir(exist_ok=True)
    pd.concat(allsig).to_csv(OUT / "replay_signals.csv")
    pd.concat(alltr).to_csv(OUT / "replay_trades.csv", index=False)
    print("wrote results_clone/replay_signals.csv and replay_trades.csv")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "status"
    if mode == "live":
        live()
    elif mode == "replay":
        replay(*sys.argv[2:4])
    else:
        status()
