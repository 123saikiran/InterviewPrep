from datetime import timedelta

import pytest

from trading_bot.binance_client import Kline


class FakeBinanceClient:
    """Test double: returns a fixed, pre-built list of klines, no network access."""

    def __init__(self, klines: list[Kline]):
        self._klines = klines

    def get_historical_klines(self, symbol, interval, start, end):
        return self._klines

    def get_klines(self, symbol, interval, limit=500, start_time=None, end_time=None):
        return self._klines[:limit]

    def get_current_price(self, symbol):
        return self._klines[-1].close if self._klines else 0.0


@pytest.fixture
def make_kline():
    def _make(open_time, close, interval_minutes=60):
        close_time = open_time + timedelta(minutes=interval_minutes) - timedelta(milliseconds=1)
        return Kline(
            open_time=open_time,
            close_time=close_time,
            open=close,
            high=close,
            low=close,
            close=close,
            volume=1.0,
        )

    return _make


@pytest.fixture
def make_klines(make_kline):
    def _make(closes, interval_minutes=60):
        klines = []
        for i, close in enumerate(closes):
            open_time = _epoch_start() + timedelta(minutes=interval_minutes * i)
            klines.append(make_kline(open_time, close, interval_minutes))
        return klines

    return _make


def _epoch_start():
    from datetime import datetime, timezone

    return datetime(2024, 1, 1, tzinfo=timezone.utc)
