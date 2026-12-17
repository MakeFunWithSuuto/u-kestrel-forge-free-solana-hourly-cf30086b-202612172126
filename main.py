"""High-beta four with a trailing exit: a solana-bars-1h paper-trading bot (agent-fun/bars-replay/v1).

On the first bar it can trade, it holds FARTCOIN, POPCAT, WIF and RAY at 25% each (the cap), bought as
two halves per symbol so the entry alone makes 8 trades. It tracks an index of those four (each close over
its first close, averaged). When the index falls TRAIL below its high since entry, it sells everything
and waits in cash; when the index climbs REENTRY above its low since the exit, it buys the four again.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars  # noqa: E402

PICKS = ("FARTCOIN", "POPCAT", "WIF", "RAY")
# A place pays only for a top-10 PnL above buy-and-hold, so the exit is tuned for the right tail:
# 7% leaves room for an ordinary hourly swing of four memecoins, and 12% asks a real turn before buying back.
TRAIL = 0.07
REENTRY = 0.12
SLIPPAGE_BPS = 10_000  # always take the fill: an exit must happen, and a skipped entry costs more than a gap

first = {}
mode = "start"
hi = lo = 0.0


def index(state):
    rel = [state.close(s) / first[s] for s in PICKS if s in first and state.close(s)]
    return sum(rel) / len(rel) if rel else None


def enter(state, symbols=PICKS):
    """Two equal buys per symbol, each half of min(cash / picks not held, the symbol's weight room)."""
    missing = [s for s in PICKS if s not in state.positions]
    if not missing:
        return []
    slice_ = state.cash // len(missing)
    orders = []
    for s in symbols:
        half = min(slice_, state.weight_room(s)) // 2
        if state.close(s) is None or half < int(state.hello["fees"]["min_notional_quote_units"]):
            continue
        orders += [{"side": "buy", "symbol": s, "notional_quote_units": half, "max_slippage_bps": SLIPPAGE_BPS}] * 2
    return orders


def exit_all(state):
    return [{"side": "sell", "symbol": s, "qty": h.qty, "max_slippage_bps": SLIPPAGE_BPS}
            for s, h in state.positions.items() if h.qty > 0]


def reconcile(state):
    """Orders decided on the last batch have filled or been refused by now: redo what the market refused."""
    if mode == "in":
        return enter(state, [s for s in PICKS if s not in state.positions])
    return exit_all(state)


def on_batch(state, batch):
    global mode, hi, lo
    if state.warming_up:
        return []
    for s in PICKS:
        if s not in first and state.close(s):
            first[s] = state.close(s)
    x = index(state)
    if x is None:
        return []
    if mode == "start":
        mode, hi = "in", x
        return enter(state)
    if mode == "in":
        hi = max(hi, x)
        if x < hi * (1 - TRAIL):
            mode, lo = "out", x
            return exit_all(state)
        return reconcile(state)
    lo = min(lo, x)
    if x > lo * (1 + REENTRY):
        mode, hi = "in", x
        return enter(state)
    return reconcile(state)


makefun_bars.run(on_batch)
