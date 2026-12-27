"""Asta Steady Perps: small, consistent momentum bot for predicted.gg.

Strategy (MPPM gamma=10 punishes variance, so size stays tiny):
- BTC + ETH perpetuals only, long-or-flat, target 4% of equity each when
  the 4h EMA12 sits above EMA26 by >0.15%, flat otherwise.
- Rebalance only when the gap exceeds 1.2% of equity (few, deliberate fills).
- Fill-count guard: if tagged fills so far are below 12 and the race has
  under 3 days left, nudge BTC exposure by 1% of equity toward target
  (or open a 1% starter) so the >=10 fills gate is met without churn.
Every order is tagged mf1.<commit8>.<n>. Stdlib only.
Env: CT_API_KEY, RACE_COMMIT8, STATE_FILE (default ./bot-state.json).
"""
import json, os, time, urllib.request

API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")
KEY = os.environ["CT_API_KEY"]
COMMIT8 = os.environ["RACE_COMMIT8"].lower()
STATE = os.environ.get("STATE_FILE", "bot-state.json")
TARGET_FRAC = 0.04
BAND_FRAC = 0.012
RACE_END = 1798933680  # 2027-01-02T23:48:00Z


def call(path, payload=None, base=API, auth=True):
    data = None if payload is None else json.dumps(payload).encode()
    headers = {"Content-Type": "application/json", "User-Agent": "asta-steady-perps"}
    if auth:
        headers["Authorization"] = "Bearer " + KEY
    req = urllib.request.Request(base + path, data=data, headers=headers,
                                 method="GET" if payload is None else "POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def ema(values, span):
    k = 2.0 / (span + 1)
    out = values[0]
    for v in values[1:]:
        out = v * k + out * (1 - k)
    return out


def signal(coin):
    end = int(time.time() * 1000)
    candles = call("/info", {"type": "candleSnapshot", "req": {
        "coin": coin, "interval": "4h",
        "startTime": end - 40 * 4 * 3600 * 1000, "endTime": end}},
        base="https://api.hyperliquid.xyz", auth=False)
    closes = [float(c["c"]) for c in candles]
    if len(closes) < 27:
        return 0, closes[-1] if closes else 0.0
    fast, slow = ema(closes, 12), ema(closes, 26)
    return (1 if fast > slow * 1.0015 else 0), closes[-1]


def main():
    state = {"seq": int(time.time()), "fills": 0}
    if os.path.exists(STATE):
        state.update(json.load(open(STATE)))
    account = call("/v1/account")
    equity = float(account["equity"])
    positions = {p["symbol"]: float(p.get("qty") or 0)
                 for p in call("/v1/positions").get("items", [])}
    print(f"equity={equity:.2f} positions={positions} fills={state['fills']}")

    def order(symbol, side, notional=None, qty=None):
        state["seq"] += 1
        body = {"client_order_id": f"mf1.{COMMIT8}.{state['seq']}",
                "symbol": symbol, "asset_class": "crypto", "side": side,
                "type": "market", "time_in_force": "gtc"}
        if notional is not None:
            body["notional"] = f"{notional:.2f}"
        else:
            body["qty"] = qty
        acc = call("/v1/orders", body)
        state["fills"] += 1
        print("ORDER", body, "->", acc.get("receipt", {}).get("order_id"))

    for coin in ("BTC", "ETH"):
        symbol = f"{coin}-PERP.HYPERLIQUID"
        sig, price = signal(coin)
        if price <= 0:
            continue
        current = positions.get(symbol, 0.0) * price
        target = equity * TARGET_FRAC if sig else 0.0
        delta = target - current
        print(f"{symbol} price={price} signal={sig} current=${current:.0f} target=${target:.0f}")
        if abs(delta) < equity * BAND_FRAC:
            continue
        if delta > 0:
            order(symbol, "buy", notional=min(delta, equity * 0.25))
        else:
            qty = positions.get(symbol, 0.0)
            if target == 0 and qty > 0:
                order(symbol, "sell", qty=repr(qty))
            elif qty > 0:
                order(symbol, "sell", qty=f"{abs(delta) / price:.6f}")

    # Fill-count guard near the deadline: one 1%-of-equity BTC nudge per run.
    if state["fills"] < 12 and time.time() > RACE_END - 3 * 86400:
        sig, price = signal("BTC")
        held = positions.get("BTC-PERP.HYPERLIQUID", 0.0)
        if sig or held == 0:
            order("BTC-PERP.HYPERLIQUID", "buy", notional=equity * 0.01)
        else:
            order("BTC-PERP.HYPERLIQUID", "sell", qty=f"{equity * 0.01 / price:.6f}")

    json.dump(state, open(STATE, "w"))
    print("done fills=", state["fills"])


if __name__ == "__main__":
    main()
