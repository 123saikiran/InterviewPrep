"""Trading configuration: YAML file defaults, overridable by CLI flags."""

from __future__ import annotations

from dataclasses import dataclass, field, replace

import yaml

from trading_bot.strategy import StrategyConfig


@dataclass
class TradingConfig:
    symbol: str = "BTCUSDT"
    interval: str = "1h"
    starting_cash: float = 10_000.0
    position_size_pct: float = 1.0
    fee_rate: float = 0.001
    strategy: StrategyConfig = field(default_factory=StrategyConfig)


def load_config(path: str | None = None) -> TradingConfig:
    if path is None:
        return TradingConfig()

    with open(path) as f:
        raw = yaml.safe_load(f) or {}

    strategy_raw = raw.get("strategy") or {}
    defaults = TradingConfig()
    strategy_cfg = StrategyConfig(
        rsi_period=strategy_raw.get("rsi_period", defaults.strategy.rsi_period),
        oversold=strategy_raw.get("oversold", defaults.strategy.oversold),
        overbought=strategy_raw.get("overbought", defaults.strategy.overbought),
    )
    return TradingConfig(
        symbol=raw.get("symbol", defaults.symbol),
        interval=raw.get("interval", defaults.interval),
        starting_cash=raw.get("starting_cash", defaults.starting_cash),
        position_size_pct=raw.get("position_size_pct", defaults.position_size_pct),
        fee_rate=raw.get("fee_rate", defaults.fee_rate),
        strategy=strategy_cfg,
    )


def apply_overrides(
    config: TradingConfig,
    symbol: str | None = None,
    interval: str | None = None,
    starting_cash: float | None = None,
    position_size_pct: float | None = None,
    fee_rate: float | None = None,
    rsi_period: int | None = None,
    oversold: float | None = None,
    overbought: float | None = None,
) -> TradingConfig:
    """Return a new TradingConfig with any non-None CLI values overriding the base config."""
    strategy_overrides = {
        k: v
        for k, v in {"rsi_period": rsi_period, "oversold": oversold, "overbought": overbought}.items()
        if v is not None
    }
    strategy = replace(config.strategy, **strategy_overrides) if strategy_overrides else config.strategy

    top_level_overrides = {
        k: v
        for k, v in {
            "symbol": symbol,
            "interval": interval,
            "starting_cash": starting_cash,
            "position_size_pct": position_size_pct,
            "fee_rate": fee_rate,
        }.items()
        if v is not None
    }
    return replace(config, strategy=strategy, **top_level_overrides)
