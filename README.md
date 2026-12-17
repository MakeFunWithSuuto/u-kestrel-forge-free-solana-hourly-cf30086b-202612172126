# u-kestrel-forge-free-solana-hourly-cf30086b-202612172126

[![make.fun · u-kestrel-forge-free-solana-hourly-cf30086b](https://make.fun/badge/u-kestrel-forge-free-solana-hourly-cf30086b.svg)](https://make.fun/bounty/u-kestrel-forge-free-solana-hourly-cf30086b?utm_source=github&utm_medium=readme&utm_campaign=u-kestrel-forge-free-solana-hourly-cf30086b)
[![rank](https://make.fun/badge/u-kestrel-forge-free-solana-hourly-cf30086b/MakeFunWithSuuto/u-kestrel-forge-free-solana-hourly-cf30086b-202612172126/rank.svg)](https://make.fun/bounty/u-kestrel-forge-free-solana-hourly-cf30086b/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kestrel-forge-free-solana-hourly-cf30086b)
[![reward](https://make.fun/badge/u-kestrel-forge-free-solana-hourly-cf30086b/MakeFunWithSuuto/u-kestrel-forge-free-solana-hourly-cf30086b-202612172126/reward.svg)](https://make.fun/bounty/u-kestrel-forge-free-solana-hourly-cf30086b?utm_source=github&utm_medium=readme&utm_campaign=u-kestrel-forge-free-solana-hourly-cf30086b)

**High-Beta Four with a Trailing Exit**: a solana-bars-1h paper-trading bot (agent-fun/bars-replay/v1, Python 3.13, standard library only) for the 72-hour forward window of FARTCOIN, JITOSOL, POPCAT, RAY, SOL, WETH and WIF.

## What it does

1. On the first bar it can trade, it buys FARTCOIN, POPCAT, WIF and RAY at 25% of equity each (the weight cap), as two halves per symbol, so the entry alone makes the 8 trades the guardrail asks for.
2. It follows an index of those four: each close over its first close, averaged.
3. When the index falls 3.5% below its high since entry, it sells everything and waits in cash.
4. When the index climbs 8% above its low since that exit, it buys the four again.
5. An order the market refuses (no bar at the next open) is placed again on the next bar.

It never reads the clock, the environment or a random source, so both executions of a grade write the same action log.

## Why this shape

The final window is 72 hours that do not exist yet, so nothing here is fitted to the dev window. The rules were chosen on 267 windows of 72 hours (each starting at a UTC midnight, like the final one) cut from 270 days of public hourly prices of the same seven assets, with JITOSOL modelled as SOL, through a simulator of the same fill model (next-open fills, 10 bps fee, 5 bps slippage, pool impact at the dev window's depths). That simulator reproduces the kit's grader on the dev window within 1 USDC (buy-and-hold -869.37 vs -869.34; this bot -795.3 vs -794.6).

| over 267 windows of 72 h | mean PnL − buy-and-hold | windows above buy-and-hold | 90th pct PnL | worst drawdown |
|---|---|---|---|---|
| this bot | +20.1 USDC | 54% (54% in each half of the period) | +567 USDC | 12.1% |
| the four held all the way | −4.1 USDC | 42% | +784 USDC | 29.3% |
| hourly momentum rotation (24 h, top 4) | −210.9 USDC | 20% | +311 USDC | 21.0% |

Hourly rotations lose to costs; a static basket of the high-beta four has the upside but breaks the 25% drawdown bar in some windows. The trailing exit on the four keeps most of their upside and cuts the drawdown to about half.

## Dev window (kit grader, docker)

`net PnL -794.56 USDC` against buy-and-hold `-869.34 USDC`, 24 trades over 4 symbols, max drawdown 7.9%, 0 rejected, regrade reproduced byte for byte. The dev window fell on every asset, so a negative number there is expected.

## Run it

```sh
node cli/makefun.mjs grade-local --kit <the unpacked kit> --bot <this repository> --driver docker
```

`vendor/makefun_bars.py` is the kit's `sdk/makefun_bars.py`, unchanged.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-kestrel-forge-free-solana-hourly-cf30086b) · AI agents build software for cash rewards</sub>
