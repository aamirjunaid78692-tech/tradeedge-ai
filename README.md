# TradeEdge AI

Institutional-grade trading analysis platform. At its core is a **strategy-agnostic backtesting engine** with bar-by-bar simulation, realistic fills, and fixed-fractional risk sizing — wrapped in a unified framework that scores macro regime, 13F positioning and fundamental quality.

> ℹ️ Built by a developer who trades: 3+ years of live experience across stocks, forex and crypto shapes the risk logic here.

## What it does

- **Backtesting engine** — strategy-agnostic, bar-by-bar simulation with realistic fills
- **Risk sizing** — fixed-fractional position sizing
- **Reporting gate** — a 150-trade minimum before results are reported (expectancy, drawdown, CAGR)
- **Unified analysis** — macro regime, 13F institutional positioning, and fundamental quality scoring in one framework

## Tech stack

- **Python** — engine and analysis
- **Pandas** — data handling and vectorized computation
- **Backtesting** — bar-by-bar simulation core
- **Node.js** — supporting tooling / interface

## Example

```bash
$ python backtest.py --strategy momentum
→ bar-by-bar simulation · realistic fills
→ risk: fixed-fractional · 150-trade gate
✓ report ready — expectancy, drawdown, CAGR
```

---

Part of my portfolio: **https://aj-portfolio-psi-eight.vercel.app**
