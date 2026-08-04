from datetime import datetime, timezone

import responses

from trading_bot import binance_client as bc
from trading_bot.binance_client import BinanceClient


def _row(open_time_ms: int, close_time_ms: int, close: float = 100.0) -> list:
    return [
        open_time_ms,
        f"{close - 1:.2f}",
        f"{close + 1:.2f}",
        f"{close - 2:.2f}",
        f"{close:.2f}",
        "10.0",
        close_time_ms,
        "0",
        0,
        "0",
        "0",
        "0",
    ]


@responses.activate
def test_get_klines_parses_rows_and_sends_expected_params():
    responses.add(
        responses.GET,
        f"{bc.BASE_URL}{bc.KLINES_ENDPOINT}",
        json=[_row(0, 3_599_999, close=100.0)],
        status=200,
    )
    client = BinanceClient()

    klines = client.get_klines("btcusdt", "1h", limit=10)

    assert len(klines) == 1
    k = klines[0]
    assert k.close == 100.0
    assert k.open_time == datetime.fromtimestamp(0, tz=timezone.utc)

    request_url = responses.calls[0].request.url
    assert "symbol=BTCUSDT" in request_url
    assert "interval=1h" in request_url
    assert "limit=10" in request_url


@responses.activate
def test_get_current_price():
    responses.add(
        responses.GET,
        f"{bc.BASE_URL}{bc.PRICE_ENDPOINT}",
        json={"symbol": "BTCUSDT", "price": "12345.67"},
        status=200,
    )
    client = BinanceClient()

    price = client.get_current_price("BTCUSDT")

    assert price == 12345.67
    assert "symbol=BTCUSDT" in responses.calls[0].request.url


@responses.activate
def test_get_historical_klines_paginates_until_short_batch(monkeypatch):
    # Force a tiny page size so two requests are needed to cover 3 rows.
    monkeypatch.setattr(bc, "MAX_KLINES_PER_REQUEST", 2)

    hour_ms = 3_600_000
    batch_1 = [_row(0, hour_ms - 1), _row(hour_ms, 2 * hour_ms - 1)]
    batch_2 = [_row(2 * hour_ms, 3 * hour_ms - 1)]

    responses.add(responses.GET, f"{bc.BASE_URL}{bc.KLINES_ENDPOINT}", json=batch_1, status=200)
    responses.add(responses.GET, f"{bc.BASE_URL}{bc.KLINES_ENDPOINT}", json=batch_2, status=200)

    client = BinanceClient(request_delay_seconds=0)
    start = datetime.fromtimestamp(0, tz=timezone.utc)
    end = datetime.fromtimestamp(3 * hour_ms / 1000, tz=timezone.utc)

    klines = client.get_historical_klines("BTCUSDT", "1h", start, end)

    assert len(responses.calls) == 2
    assert len(klines) == 3
    assert klines[0].open_time == datetime.fromtimestamp(0, tz=timezone.utc)
    assert klines[-1].open_time == datetime.fromtimestamp(2 * hour_ms / 1000, tz=timezone.utc)


@responses.activate
def test_get_historical_klines_stops_on_empty_batch():
    responses.add(responses.GET, f"{bc.BASE_URL}{bc.KLINES_ENDPOINT}", json=[], status=200)

    client = BinanceClient(request_delay_seconds=0)
    start = datetime.fromtimestamp(0, tz=timezone.utc)
    end = datetime.fromtimestamp(10_000, tz=timezone.utc)

    klines = client.get_historical_klines("BTCUSDT", "1h", start, end)

    assert klines == []
    assert len(responses.calls) == 1
