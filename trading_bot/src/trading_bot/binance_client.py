"""Thin wrapper around Binance's PUBLIC market-data REST endpoints.

No API key is used or required anywhere in this module — only endpoints
that Binance serves without authentication (klines, ticker price).
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from datetime import datetime, timezone

import requests

BASE_URL = "https://api.binance.com"
KLINES_ENDPOINT = "/api/v3/klines"
PRICE_ENDPOINT = "/api/v3/ticker/price"

# Binance caps a single /klines request at 1000 rows.
MAX_KLINES_PER_REQUEST = 1000


@dataclass(frozen=True)
class Kline:
    open_time: datetime
    close_time: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


def _to_ms(dt: datetime) -> int:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return int(dt.timestamp() * 1000)


def _parse_kline(row: list) -> Kline:
    return Kline(
        open_time=datetime.fromtimestamp(row[0] / 1000, tz=timezone.utc),
        close_time=datetime.fromtimestamp(row[6] / 1000, tz=timezone.utc),
        open=float(row[1]),
        high=float(row[2]),
        low=float(row[3]),
        close=float(row[4]),
        volume=float(row[5]),
    )


class BinanceClient:
    """Public market-data client. Every method here hits an unauthenticated endpoint."""

    def __init__(
        self,
        base_url: str = BASE_URL,
        timeout: float = 10.0,
        request_delay_seconds: float = 0.2,
        session: requests.Session | None = None,
    ):
        self.base_url = base_url
        self.timeout = timeout
        self.request_delay_seconds = request_delay_seconds
        self.session = session or requests.Session()

    def get_klines(
        self,
        symbol: str,
        interval: str,
        limit: int = 500,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
    ) -> list[Kline]:
        params: dict = {
            "symbol": symbol.upper(),
            "interval": interval,
            "limit": min(limit, MAX_KLINES_PER_REQUEST),
        }
        if start_time is not None:
            params["startTime"] = _to_ms(start_time)
        if end_time is not None:
            params["endTime"] = _to_ms(end_time)

        response = self.session.get(
            f"{self.base_url}{KLINES_ENDPOINT}", params=params, timeout=self.timeout
        )
        response.raise_for_status()
        return [_parse_kline(row) for row in response.json()]

    def get_historical_klines(
        self, symbol: str, interval: str, start: datetime, end: datetime
    ) -> list[Kline]:
        """Paginate through Binance's 1000-row-per-request limit to cover [start, end]."""
        all_klines: list[Kline] = []
        cursor = start

        while cursor < end:
            batch = self.get_klines(
                symbol,
                interval,
                limit=MAX_KLINES_PER_REQUEST,
                start_time=cursor,
                end_time=end,
            )
            if not batch:
                break

            all_klines.extend(batch)

            last_close = batch[-1].close_time
            if last_close <= cursor:
                # Safety net against a pathological non-advancing response.
                break
            cursor = last_close

            if len(batch) < MAX_KLINES_PER_REQUEST:
                break

            time.sleep(self.request_delay_seconds)

        # De-duplicate on open_time in case of overlapping boundary rows, keep order.
        seen: set[datetime] = set()
        deduped: list[Kline] = []
        for k in all_klines:
            if k.open_time not in seen:
                seen.add(k.open_time)
                deduped.append(k)
        return deduped

    def get_current_price(self, symbol: str) -> float:
        response = self.session.get(
            f"{self.base_url}{PRICE_ENDPOINT}",
            params={"symbol": symbol.upper()},
            timeout=self.timeout,
        )
        response.raise_for_status()
        return float(response.json()["price"])
