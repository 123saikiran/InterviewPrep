# trading_bot

An educational RSI mean-reversion crypto trading bot for Binance, with historical
backtesting and local paper trading.

> **This project never places real orders and never uses an API key.** Market data
> comes only from Binance's public endpoints. "Paper trading" means the bot tracks
> a simulated cash/position balance in memory against real live prices — no funds
> are ever at risk. Treat any strategy here as unproven until it has been backtested
> across multiple market regimes *and* validated with weeks of live paper trading;
> going live with real money is a deliberate, separate future decision, not something
> this codebase does for you.

## Strategy

Long-only RSI mean reversion: buy when RSI drops below an oversold threshold
(default 30), sell when RSI rises above an overbought threshold (default 70).
No shorting, no leverage, one position at a time. Trades only happen on the
close of a fully-formed candle — never a candle still in progress — in both
backtest and paper-trading mode, so backtest results are a meaningful guide
to live behavior.

## Setup

```bash
cd trading_bot
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Add `.[plot]` too if you want `--plot` PNG equity curves: `pip install -e ".[dev,plot]"`.

## Usage

### Backtest

```bash
python -m trading_bot backtest \
  --symbol BTCUSDT --interval 1h \
  --start 2024-01-01 --end 2024-06-01 \
  --config configs/default.yaml \
  --output-dir results/ --plot
```

Prints a console summary (strategy return, **buy-and-hold return for comparison**,
win rate, max drawdown, trade count) and writes `trades.csv` + `equity_curve.csv`
(and `equity_curve.png` with `--plot`) to a timestamped folder under `results/`.

The buy-and-hold comparison matters: if the strategy doesn't beat simply holding
the asset over the same period, net of simulated fees, there's no reason to trade
it instead of holding.

### Paper trading (live, simulated)

```bash
python -m trading_bot paper-trade \
  --symbol BTCUSDT --interval 1h \
  --config configs/default.yaml \
  --poll-interval 30
```

Polls Binance's public REST API every `--poll-interval` seconds, and only acts
when a new candle has actually closed. Logs to the console and to
`logs/paper_trade_<date>.log`, with each fill also appended to
`logs/trades_<date>.csv`. Press Ctrl+C to stop — this prints a final portfolio
summary and exits cleanly. State is in-memory only for the run (no resume
across restarts).

### Dashboard (live analytics, in your browser)

```bash
python -m trading_bot dashboard
```

Starts a plain local static file server (stdlib only, no backend, no API key)
and opens `dashboard.html` in your browser. The page itself fetches Binance's
public REST endpoints (klines + current price) directly client-side and runs
the exact same RSI/strategy/portfolio logic as the Python bot — reimplemented
in JS and checked against the same test vectors as `tests/test_indicators.py`,
`test_strategy.py`, and `test_portfolio.py` — to show:

- live price + RSI(14) charts, with an opt-in, clearly-labeled **speculative**
  price forecast (linear trend + widening uncertainty band — illustrative
  only, not a signal, not used by the strategy)
- equity curve vs. buy-and-hold, win rate, max drawdown, trade count
- a live trade log

If it can't reach Binance from wherever it's opened (e.g. a network-restricted
environment), it automatically falls back to a clearly-labeled simulated
price feed so the layout and analytics are still previewable. `--port` picks
the local port (default 8765); `--no-browser` skips auto-opening a tab.

## Configuration

`configs/default.yaml` holds the defaults; copy it to make named presets
(e.g. `configs/eth_aggressive.yaml`) and pass `--config path/to/file.yaml`.
Any CLI flag (`--symbol`, `--rsi-period`, `--oversold`, etc.) overrides the
config file for that run.

```yaml
symbol: BTCUSDT
interval: 1h
starting_cash: 10000.0
position_size_pct: 1.0   # fraction of cash spent per BUY
fee_rate: 0.001           # simulated trading fee

strategy:
  rsi_period: 14
  oversold: 30.0
  overbought: 70.0
```

## Tests

```bash
pytest
```

All tests are offline — the Binance client is mocked (`responses` library) or
replaced with a fixture-driven fake, so the suite never touches the network.

## Project layout

```
src/trading_bot/
├── binance_client.py   # public REST wrapper (klines, current price) — no API key
├── indicators.py        # hand-rolled Wilder's RSI
├── strategy.py           # signal generation (BUY/SELL/HOLD)
├── portfolio.py          # simulated portfolio + fill engine, shared by both modes
├── backtest.py            # historical replay loop
├── paper_trade.py         # live polling loop
├── reporting.py            # console summaries, CSV/plot output
├── config.py                # YAML config + CLI override merging
└── cli.py                    # `backtest` / `paper-trade` subcommands
```
