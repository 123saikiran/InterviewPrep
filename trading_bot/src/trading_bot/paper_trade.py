"""Live paper-trading loop: polls Binance public data, trades only on newly-closed candles.

No real orders are ever placed — this drives the exact same
strategy.generate_signal() / portfolio.apply_signal() path as backtest.py,
just fed by live polling instead of a pre-fetched historical list.
"""

from __future__ import annotations

import logging
import time
from datetime import datetime, timezone
from pathlib import Path

from trading_bot.binance_client import BinanceClient
from trading_bot.portfolio import SimulatedPortfolio, apply_signal
from trading_bot.reporting import append_trade_csv, print_summary
from trading_bot.strategy import RsiMeanReversionStrategy


def run_paper_trade(
    client: BinanceClient,
    strategy: RsiMeanReversionStrategy,
    symbol: str,
    interval: str,
    starting_cash: float,
    position_size_pct: float,
    fee_rate: float,
    poll_interval_seconds: float = 30.0,
    trades_csv_path: Path | None = None,
    logger: logging.Logger | None = None,
) -> SimulatedPortfolio:
    logger = logger or logging.getLogger("trading_bot")
    portfolio = SimulatedPortfolio(starting_cash)

    lookback = max(strategy.config.rsi_period * 3, 50)
    closes: list[float] = []
    last_close_time: datetime | None = None

    logger.info(
        "Starting paper trading for %s (%s) — simulated portfolio only, no real orders placed.",
        symbol,
        interval,
    )

    try:
        while True:
            klines = client.get_klines(symbol, interval, limit=lookback)
            now = datetime.now(timezone.utc)
            closed = [k for k in klines if k.close_time <= now]

            if not closed:
                time.sleep(poll_interval_seconds)
                continue

            latest = closed[-1]

            if last_close_time is None:
                # Seed history on first poll; don't trade on the backlog, only on
                # candles that close from here on, matching real-time behavior.
                closes = [k.close for k in closed]
                last_close_time = latest.close_time
                logger.info(
                    "Seeded %d historical closes, latest close_time=%s", len(closes), last_close_time
                )
            elif latest.close_time > last_close_time:
                closes.append(latest.close)
                signal = strategy.generate_signal(closes, portfolio.has_open_position())
                fill = apply_signal(
                    portfolio, signal, latest.close_time, latest.close, position_size_pct, fee_rate
                )
                portfolio.mark_to_market(latest.close_time, latest.close)
                last_close_time = latest.close_time

                if fill:
                    logger.info(
                        "%s %.8f %s @ %.2f (fee %.4f)", fill.side, fill.quantity, symbol, fill.price, fill.fee
                    )
                    if trades_csv_path:
                        append_trade_csv(trades_csv_path, fill)
                else:
                    logger.info("Candle closed @ %.2f — signal=%s, no fill", latest.close, signal.value)

            time.sleep(poll_interval_seconds)
    except KeyboardInterrupt:
        logger.info("Stopping paper trading (Ctrl+C).")

    print_summary(f"Paper Trading Summary: {symbol}", portfolio.summary())
    return portfolio
