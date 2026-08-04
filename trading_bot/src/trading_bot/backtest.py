"""Backtest runner: replays historical klines through the shared strategy + portfolio engine."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from trading_bot.binance_client import BinanceClient, Kline
from trading_bot.portfolio import SimulatedPortfolio, apply_signal
from trading_bot.strategy import RsiMeanReversionStrategy


@dataclass
class BacktestResult:
    portfolio: SimulatedPortfolio
    klines: list[Kline]


def run_backtest(
    client: BinanceClient,
    strategy: RsiMeanReversionStrategy,
    symbol: str,
    interval: str,
    start: datetime,
    end: datetime,
    starting_cash: float,
    position_size_pct: float,
    fee_rate: float,
) -> BacktestResult:
    klines = client.get_historical_klines(symbol, interval, start, end)
    portfolio = SimulatedPortfolio(starting_cash)

    closes: list[float] = []
    for kline in klines:
        closes.append(kline.close)
        signal = strategy.generate_signal(closes, portfolio.has_open_position())
        apply_signal(
            portfolio,
            signal,
            kline.close_time,
            kline.close,
            position_size_pct,
            fee_rate,
        )
        portfolio.mark_to_market(kline.close_time, kline.close)

    return BacktestResult(portfolio=portfolio, klines=klines)
