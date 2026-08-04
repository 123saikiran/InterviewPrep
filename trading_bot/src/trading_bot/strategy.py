"""RSI mean-reversion signal generation. Stateless — no cash/fill knowledge."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from trading_bot.indicators import compute_rsi


class Signal(Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


@dataclass
class StrategyConfig:
    rsi_period: int = 14
    oversold: float = 30.0
    overbought: float = 70.0


class RsiMeanReversionStrategy:
    """Long-only: buy when oversold and flat, sell when overbought and holding."""

    def __init__(self, config: StrategyConfig):
        self.config = config

    def generate_signal(self, closes: list[float], has_open_position: bool) -> Signal:
        rsi_values = compute_rsi(closes, period=self.config.rsi_period)
        latest_rsi = rsi_values[-1] if rsi_values else None
        if latest_rsi is None:
            return Signal.HOLD

        if not has_open_position and latest_rsi < self.config.oversold:
            return Signal.BUY
        if has_open_position and latest_rsi > self.config.overbought:
            return Signal.SELL
        return Signal.HOLD
