from trading_bot.config import TradingConfig, apply_overrides, load_config


def test_load_config_none_returns_defaults():
    config = load_config(None)
    assert config == TradingConfig()


def test_load_config_from_yaml(tmp_path):
    path = tmp_path / "custom.yaml"
    path.write_text(
        """
symbol: ETHUSDT
interval: 4h
starting_cash: 500.0
strategy:
  rsi_period: 21
  oversold: 25.0
"""
    )

    config = load_config(str(path))

    assert config.symbol == "ETHUSDT"
    assert config.interval == "4h"
    assert config.starting_cash == 500.0
    assert config.strategy.rsi_period == 21
    assert config.strategy.oversold == 25.0
    # untouched fields keep their defaults
    assert config.strategy.overbought == 70.0
    assert config.fee_rate == 0.001


def test_apply_overrides_only_changes_provided_fields():
    base = TradingConfig()

    updated = apply_overrides(base, symbol="ETHUSDT", oversold=25.0)

    assert updated.symbol == "ETHUSDT"
    assert updated.strategy.oversold == 25.0
    assert updated.interval == base.interval
    assert updated.strategy.overbought == base.strategy.overbought
    # original untouched
    assert base.symbol == "BTCUSDT"
