"""Console summaries and CSV/plot output for backtests and paper-trading runs."""

from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path

from trading_bot.backtest import BacktestResult
from trading_bot.binance_client import Kline
from trading_bot.portfolio import Fill, PortfolioSummary


def compute_buy_and_hold_return_pct(klines: list[Kline]) -> float:
    if not klines or not klines[0].close:
        return 0.0
    first, last = klines[0].close, klines[-1].close
    return (last - first) / first * 100


def print_summary(
    title: str,
    summary: PortfolioSummary,
    buy_and_hold_return_pct: float | None = None,
) -> None:
    print(f"\n=== {title} ===")
    print(f"Starting cash:       {summary.starting_cash:,.2f}")
    print(f"Final equity:        {summary.final_equity:,.2f}")
    print(f"Strategy return:     {summary.total_return_pct:+.2f}%")
    if buy_and_hold_return_pct is not None:
        print(f"Buy & hold return:   {buy_and_hold_return_pct:+.2f}%")
        edge = summary.total_return_pct - buy_and_hold_return_pct
        print(f"Edge vs buy & hold:  {edge:+.2f}%")
    print(f"Number of trades:    {summary.num_trades}")
    print(f"Win rate:            {summary.win_rate_pct:.1f}%")
    print(f"Max drawdown:        {summary.max_drawdown_pct:.2f}%")
    print("=" * 40)


def print_backtest_summary(symbol: str, result: BacktestResult) -> None:
    bh_return = compute_buy_and_hold_return_pct(result.klines)
    print_summary(f"Backtest Summary: {symbol}", result.portfolio.summary(), bh_return)


def write_backtest_outputs(symbol: str, result: BacktestResult, output_dir: str) -> Path:
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = Path(output_dir) / f"backtest_{symbol}_{timestamp}"
    run_dir.mkdir(parents=True, exist_ok=True)

    with open(run_dir / "trades.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "side", "price", "quantity", "fee", "realized_pnl"])
        for fill in result.portfolio.fills:
            writer.writerow(
                [
                    fill.timestamp.isoformat(),
                    fill.side,
                    fill.price,
                    fill.quantity,
                    fill.fee,
                    fill.realized_pnl,
                ]
            )

    with open(run_dir / "equity_curve.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "equity"])
        for ts, equity in result.portfolio.equity_curve:
            writer.writerow([ts.isoformat(), equity])

    return run_dir


def plot_equity_curve(result: BacktestResult, run_dir: Path) -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed — run `pip install -e '.[plot]'` to enable --plot")
        return

    timestamps = [ts for ts, _ in result.portfolio.equity_curve]
    equities = [equity for _, equity in result.portfolio.equity_curve]

    plt.figure(figsize=(10, 5))
    plt.plot(timestamps, equities)
    plt.title("Equity Curve")
    plt.xlabel("Time")
    plt.ylabel("Equity")
    plt.tight_layout()

    out_path = run_dir / "equity_curve.png"
    plt.savefig(out_path)
    plt.close()
    print(f"Saved equity curve plot to {out_path}")


def append_trade_csv(path: Path, fill: Fill) -> None:
    is_new = not path.exists()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", newline="") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(["timestamp", "side", "price", "quantity", "fee", "realized_pnl"])
        writer.writerow(
            [fill.timestamp.isoformat(), fill.side, fill.price, fill.quantity, fill.fee, fill.realized_pnl]
        )
