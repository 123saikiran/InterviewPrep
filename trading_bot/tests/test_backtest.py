from datetime import datetime, timezone

from tests.conftest import FakeBinanceClient
from trading_bot.backtest import run_backtest
from trading_bot.strategy import RsiMeanReversionStrategy, StrategyConfig

# Dip down (drives RSI to 0, oversold -> BUY) then climb sharply
# (drives RSI to 100, overbought -> SELL), one full round trip.
CLOSES = [50, 49, 48, 47, 46, 45, 44, 43, 42, 41, 40, 41, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90]


def test_backtest_executes_one_full_round_trip(make_klines):
    klines = make_klines(CLOSES)
    client = FakeBinanceClient(klines)
    strategy = RsiMeanReversionStrategy(StrategyConfig(rsi_period=5, oversold=30.0, overbought=70.0))

    result = run_backtest(
        client=client,
        strategy=strategy,
        symbol="BTCUSDT",
        interval="1h",
        start=datetime(2024, 1, 1, tzinfo=timezone.utc),
        end=datetime(2024, 1, 2, tzinfo=timezone.utc),
        starting_cash=1000.0,
        position_size_pct=1.0,
        fee_rate=0.0,
    )

    assert len(result.klines) == len(CLOSES)
    assert len(result.portfolio.equity_curve) == len(CLOSES)

    sides = [f.side for f in result.portfolio.fills]
    assert sides == ["BUY", "SELL"]

    summary = result.portfolio.summary()
    assert summary.num_trades == 1
    # bought low during the dip, sold high during the climb -> profitable
    assert summary.total_return_pct > 0


def test_backtest_with_no_klines_is_a_noop(make_klines):
    client = FakeBinanceClient([])
    strategy = RsiMeanReversionStrategy(StrategyConfig())

    result = run_backtest(
        client=client,
        strategy=strategy,
        symbol="BTCUSDT",
        interval="1h",
        start=datetime(2024, 1, 1, tzinfo=timezone.utc),
        end=datetime(2024, 1, 2, tzinfo=timezone.utc),
        starting_cash=1000.0,
        position_size_pct=1.0,
        fee_rate=0.0,
    )

    assert result.klines == []
    assert result.portfolio.fills == []
    assert result.portfolio.cash == 1000.0
