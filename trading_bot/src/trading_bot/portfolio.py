"""Simulated portfolio and order-fill engine.

This is the shared execution logic used identically by backtest.py and
paper_trade.py — no real orders are ever placed anywhere in this module.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from trading_bot.strategy import Signal


@dataclass
class Fill:
    timestamp: datetime
    side: str  # "BUY" or "SELL"
    price: float
    quantity: float
    fee: float
    realized_pnl: float | None = None  # set only on SELL fills


@dataclass
class Position:
    quantity: float = 0.0
    avg_entry_price: float = 0.0


@dataclass
class PortfolioSummary:
    starting_cash: float
    final_equity: float
    total_return_pct: float
    num_trades: int
    win_rate_pct: float
    max_drawdown_pct: float


class SimulatedPortfolio:
    def __init__(self, starting_cash: float):
        self.starting_cash = starting_cash
        self.cash = starting_cash
        self.position = Position()
        self.fills: list[Fill] = []
        self.equity_curve: list[tuple[datetime, float]] = []

    def has_open_position(self) -> bool:
        return self.position.quantity > 0

    def mark_to_market(self, timestamp: datetime, price: float) -> float:
        equity = self.cash + self.position.quantity * price
        self.equity_curve.append((timestamp, equity))
        return equity

    def summary(self) -> PortfolioSummary:
        final_equity = self.equity_curve[-1][1] if self.equity_curve else self.cash
        total_return_pct = (
            (final_equity - self.starting_cash) / self.starting_cash * 100
            if self.starting_cash
            else 0.0
        )
        sell_fills = [f for f in self.fills if f.side == "SELL"]
        num_trades = len(sell_fills)
        wins = sum(1 for f in sell_fills if (f.realized_pnl or 0.0) > 0)
        win_rate_pct = (wins / num_trades * 100) if num_trades else 0.0

        return PortfolioSummary(
            starting_cash=self.starting_cash,
            final_equity=final_equity,
            total_return_pct=total_return_pct,
            num_trades=num_trades,
            win_rate_pct=win_rate_pct,
            max_drawdown_pct=self._max_drawdown_pct(),
        )

    def _max_drawdown_pct(self) -> float:
        if not self.equity_curve:
            return 0.0
        peak = self.equity_curve[0][1]
        max_dd = 0.0
        for _, equity in self.equity_curve:
            peak = max(peak, equity)
            if peak > 0:
                max_dd = max(max_dd, (peak - equity) / peak * 100)
        return max_dd


def apply_signal(
    portfolio: SimulatedPortfolio,
    signal: Signal,
    timestamp: datetime,
    price: float,
    position_size_pct: float,
    fee_rate: float,
) -> Fill | None:
    """Simulate the fill for `signal` at `price`. Mutates `portfolio` in place.

    BUY: only acts if flat. Spends `position_size_pct` of available cash,
    net of a simulated fee, converted to quantity at `price`.
    SELL: only acts if holding. Liquidates the full position at `price`,
    net of fee, and realizes PnL back into cash.
    """
    if signal == Signal.BUY and not portfolio.has_open_position():
        spend = portfolio.cash * position_size_pct
        if spend <= 0:
            return None
        fee = spend * fee_rate
        quantity = (spend - fee) / price

        portfolio.cash -= spend
        portfolio.position = Position(quantity=quantity, avg_entry_price=price)

        fill = Fill(timestamp=timestamp, side="BUY", price=price, quantity=quantity, fee=fee)
        portfolio.fills.append(fill)
        return fill

    if signal == Signal.SELL and portfolio.has_open_position():
        quantity = portfolio.position.quantity
        proceeds = quantity * price
        fee = proceeds * fee_rate
        net_proceeds = proceeds - fee
        cost_basis = quantity * portfolio.position.avg_entry_price
        realized_pnl = net_proceeds - cost_basis

        portfolio.cash += net_proceeds
        portfolio.position = Position()

        fill = Fill(
            timestamp=timestamp,
            side="SELL",
            price=price,
            quantity=quantity,
            fee=fee,
            realized_pnl=realized_pnl,
        )
        portfolio.fills.append(fill)
        return fill

    return None
