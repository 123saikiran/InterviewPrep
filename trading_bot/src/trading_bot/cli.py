"""CLI entrypoints: `backtest`, `paper-trade`, `dashboard`. All simulation-only, no real orders."""

from __future__ import annotations

import functools
import http.server
import webbrowser
from datetime import datetime, timezone
from pathlib import Path

import click

from trading_bot.backtest import run_backtest
from trading_bot.binance_client import BinanceClient
from trading_bot.config import load_config, apply_overrides
from trading_bot.logging_setup import setup_logging
from trading_bot.paper_trade import run_paper_trade
from trading_bot.reporting import plot_equity_curve, print_backtest_summary, write_backtest_outputs
from trading_bot.strategy import RsiMeanReversionStrategy


def _strategy_options(func):
    for decorator in [
        click.option("--symbol", default=None, help="Trading pair, e.g. BTCUSDT"),
        click.option("--interval", default=None, help="Kline interval, e.g. 1h, 4h, 1d"),
        click.option("--config", "config_path", default=None, type=click.Path(exists=True), help="YAML config file"),
        click.option("--starting-cash", default=None, type=float),
        click.option("--position-size-pct", default=None, type=float, help="Fraction of cash spent per BUY"),
        click.option("--fee-rate", default=None, type=float, help="Simulated per-trade fee, e.g. 0.001 = 0.1%"),
        click.option("--rsi-period", default=None, type=int),
        click.option("--oversold", default=None, type=float),
        click.option("--overbought", default=None, type=float),
    ]:
        func = decorator(func)
    return func


def _build_config(config_path, symbol, interval, starting_cash, position_size_pct, fee_rate, rsi_period, oversold, overbought):
    cfg = load_config(config_path)
    return apply_overrides(
        cfg,
        symbol=symbol,
        interval=interval,
        starting_cash=starting_cash,
        position_size_pct=position_size_pct,
        fee_rate=fee_rate,
        rsi_period=rsi_period,
        oversold=oversold,
        overbought=overbought,
    )


@click.group()
def cli():
    """RSI mean-reversion crypto trading bot — backtesting and local paper trading.

    Simulation only. No API keys are used and no real orders are ever placed.
    """


@cli.command()
@_strategy_options
@click.option("--start", required=True, help="Backtest start date, ISO format e.g. 2024-01-01")
@click.option("--end", required=True, help="Backtest end date, ISO format e.g. 2024-06-01")
@click.option("--output-dir", default="results", help="Where to write trades.csv / equity_curve.csv")
@click.option("--plot", is_flag=True, default=False, help="Also save an equity curve PNG (requires matplotlib)")
def backtest(
    symbol, interval, config_path, starting_cash, position_size_pct, fee_rate,
    rsi_period, oversold, overbought, start, end, output_dir, plot,
):
    """Run a backtest against historical Binance klines."""
    cfg = _build_config(config_path, symbol, interval, starting_cash, position_size_pct, fee_rate, rsi_period, oversold, overbought)

    start_dt = datetime.fromisoformat(start).replace(tzinfo=timezone.utc)
    end_dt = datetime.fromisoformat(end).replace(tzinfo=timezone.utc)

    client = BinanceClient()
    strategy = RsiMeanReversionStrategy(cfg.strategy)

    result = run_backtest(
        client=client,
        strategy=strategy,
        symbol=cfg.symbol,
        interval=cfg.interval,
        start=start_dt,
        end=end_dt,
        starting_cash=cfg.starting_cash,
        position_size_pct=cfg.position_size_pct,
        fee_rate=cfg.fee_rate,
    )

    print_backtest_summary(cfg.symbol, result)
    run_dir = write_backtest_outputs(cfg.symbol, result, output_dir)
    click.echo(f"Wrote trades.csv and equity_curve.csv to {run_dir}")

    if plot:
        plot_equity_curve(result, run_dir)


@cli.command(name="paper-trade")
@_strategy_options
@click.option("--poll-interval", default=30.0, type=float, help="Seconds between polls of Binance public data")
@click.option("--log-dir", default="logs", help="Where to write the paper-trade log and trades CSV")
def paper_trade_cmd(
    symbol, interval, config_path, starting_cash, position_size_pct, fee_rate,
    rsi_period, oversold, overbought, poll_interval, log_dir,
):
    """Run live paper trading (simulated portfolio, no real orders) against Binance public data."""
    cfg = _build_config(config_path, symbol, interval, starting_cash, position_size_pct, fee_rate, rsi_period, oversold, overbought)

    today = datetime.now(timezone.utc).strftime("%Y%m%d")
    log_file = str(Path(log_dir) / f"paper_trade_{today}.log")
    logger = setup_logging(log_file)
    trades_csv = Path(log_dir) / f"trades_{today}.csv"

    client = BinanceClient()
    strategy = RsiMeanReversionStrategy(cfg.strategy)

    run_paper_trade(
        client=client,
        strategy=strategy,
        symbol=cfg.symbol,
        interval=cfg.interval,
        starting_cash=cfg.starting_cash,
        position_size_pct=cfg.position_size_pct,
        fee_rate=cfg.fee_rate,
        poll_interval_seconds=poll_interval,
        trades_csv_path=trades_csv,
        logger=logger,
    )


@cli.command()
@click.option("--port", default=8765, type=int, help="Local port to serve the dashboard on")
@click.option("--no-browser", is_flag=True, default=False, help="Don't auto-open a browser tab")
def dashboard(port, no_browser):
    """Serve the live dashboard locally (real Binance data fetched client-side in your browser).

    This starts a plain local static file server — no backend, no API key. The
    dashboard page itself fetches Binance's public REST endpoints directly from
    your browser and simulates a portfolio against those prices; it falls back
    to a clearly-labeled simulated feed if it can't reach Binance from wherever
    it's opened.
    """
    web_dir = Path(__file__).parent / "web"
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(web_dir))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    url = f"http://127.0.0.1:{port}/dashboard.html"

    click.echo(f"Serving dashboard at {url} (Ctrl+C to stop)")
    if not no_browser:
        webbrowser.open(url)

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        click.echo("\nStopping dashboard server.")
    finally:
        httpd.server_close()


def main():
    cli()


if __name__ == "__main__":
    main()
