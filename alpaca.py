"""Tiny Alpaca REST client. PAPER ONLY: it refuses to run against any non-paper trading URL."""
import os
import time
from pathlib import Path

import pandas as pd
import requests

TRADE = os.environ.get("ALPACA_BASE_URL", "https://paper-api.alpaca.markets").rstrip("/")
DATA = "https://data.alpaca.markets"
if "paper-api" not in TRADE:
    raise SystemExit(f"Refusing to run: {TRADE} is not Alpaca's PAPER endpoint. This bot is paper-only.")


def _load_env_file():
    """Local runs: read ALPACA_* from TradingCopilot/.env if not already in the environment (GitHub uses secrets)."""
    for p in [Path(__file__).resolve().parent / ".env", Path(__file__).resolve().parent.parent / ".env"]:
        if p.exists():
            for line in p.read_text(encoding="utf-8").splitlines():
                if "=" in line and line.strip().startswith("ALPACA_"):
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def _headers():
    _load_env_file()
    key = (os.environ.get("ALPACA_API_KEY") or "").strip().strip('"').strip("'")
    sec = (os.environ.get("ALPACA_SECRET_KEY") or "").strip().strip('"').strip("'")
    if not key or not sec:
        raise SystemExit("ALPACA_API_KEY / ALPACA_SECRET_KEY are not set (.env locally, repo secrets on GitHub).")
    return {"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": sec}


def _req(method, url, **kw):
    for attempt in range(4):
        try:
            r = requests.request(method, url, headers=_headers(), timeout=20, **kw)
        except requests.RequestException as e:
            if attempt == 3:
                raise
            time.sleep(2 + 3 * attempt)
            continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(2 + 3 * attempt)
            continue
        return r
    return r


def get(path, base=TRADE, **params):
    r = _req("GET", base + path, params=params)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    return r.json()


# ------------------------------------------------------------------ account / calendar
def account():
    return get("/v2/account")


def calendar(day):
    """('09:30', '16:00') for a trading day, None if the market is closed that day."""
    rows = get("/v2/calendar", start=str(day), end=str(day)) or []
    rows = [r for r in rows if r["date"] == str(day)]
    return (rows[0]["open"], rows[0]["close"]) if rows else None


def trading_days(start, end):
    return [r["date"] for r in (get("/v2/calendar", start=str(start), end=str(end)) or [])]


def position_qty(symbol):
    p = get(f"/v2/positions/{symbol}")
    return 0 if p is None else int(float(p["qty"]))


# ------------------------------------------------------------------ orders
def submit(symbol, qty, side, tif, client_id):
    """Market order. tif='day' (now) or 'cls' (market-on-close; must be sent before 15:50 ET)."""
    body = dict(symbol=symbol, qty=str(int(qty)), side=side, type="market", time_in_force=tif,
                client_order_id=client_id)
    r = _req("POST", TRADE + "/v2/orders", json=body)
    if r.status_code == 422 and "client_order_id" in r.text:          # already sent (re-run): fetch it instead
        return order(client_id)
    if r.status_code >= 400:
        raise RuntimeError(f"order rejected {r.status_code}: {r.text}")
    return r.json()


def order(client_id):
    return get("/v2/orders:by_client_order_id", client_order_id=client_id)


def wait_fill(client_id, timeout=60):
    t_end = time.time() + timeout
    o = order(client_id)
    while o and o["status"] not in ("filled", "canceled", "expired", "rejected") and time.time() < t_end:
        time.sleep(2)
        o = order(client_id)
    return o


# ------------------------------------------------------------------ market data
def bars(symbol, start, end, feed):
    """1-minute bars [start, end) as a DataFrame (UTC index; open/high/low/close/volume/instrument_id).
    feed='sip' (all exchanges; free plan only if end is 15+ minutes ago) or 'iex' (live, one exchange)."""
    rows, token = [], None
    while True:
        p = dict(timeframe="1Min", start=pd.Timestamp(start).tz_convert("UTC").isoformat(),
                 end=pd.Timestamp(end).tz_convert("UTC").isoformat(), feed=feed, limit=10000, adjustment="raw")
        if token:
            p["page_token"] = token
        j = get(f"/v2/stocks/{symbol}/bars", base=DATA, **p) or {}
        rows += j.get("bars") or []
        token = j.get("next_page_token")
        if not token:
            break
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=["open", "high", "low", "close", "volume", "instrument_id"])
    df.index = pd.to_datetime(df["t"], utc=True)
    df = df.rename(columns=dict(o="open", h="high", l="low", c="close", v="volume"))
    df["instrument_id"] = 0
    return df[["open", "high", "low", "close", "volume", "instrument_id"]]
