from trading_bot.strategy import RsiMeanReversionStrategy, Signal, StrategyConfig

INCREASING = [float(c) for c in range(1, 30)]  # RSI -> 100 (overbought)
DECREASING = [float(c) for c in range(30, 1, -1)]  # RSI -> 0 (oversold)
FLAT = [100.0] * 30  # RSI -> 50 (neutral)


def _strategy(period=14, oversold=30.0, overbought=70.0):
    return RsiMeanReversionStrategy(StrategyConfig(rsi_period=period, oversold=oversold, overbought=overbought))


def test_buys_when_oversold_and_flat():
    strategy = _strategy()
    signal = strategy.generate_signal(DECREASING, has_open_position=False)
    assert signal == Signal.BUY


def test_holds_when_oversold_but_already_holding():
    strategy = _strategy()
    signal = strategy.generate_signal(DECREASING, has_open_position=True)
    assert signal == Signal.HOLD


def test_sells_when_overbought_and_holding():
    strategy = _strategy()
    signal = strategy.generate_signal(INCREASING, has_open_position=True)
    assert signal == Signal.SELL


def test_holds_when_overbought_but_flat():
    strategy = _strategy()
    signal = strategy.generate_signal(INCREASING, has_open_position=False)
    assert signal == Signal.HOLD


def test_holds_on_neutral_rsi_regardless_of_position():
    strategy = _strategy()
    assert strategy.generate_signal(FLAT, has_open_position=False) == Signal.HOLD
    assert strategy.generate_signal(FLAT, has_open_position=True) == Signal.HOLD


def test_holds_when_insufficient_warmup_data():
    strategy = _strategy(period=14)
    signal = strategy.generate_signal([1.0, 2.0, 3.0], has_open_position=False)
    assert signal == Signal.HOLD
