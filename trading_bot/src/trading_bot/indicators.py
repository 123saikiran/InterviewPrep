"""Technical indicators. Pure functions operating on plain lists — no pandas."""

from __future__ import annotations


def compute_rsi(closes: list[float], period: int = 14) -> list[float | None]:
    """Wilder's-smoothed RSI, aligned to `closes`.

    Entry i is None until index `period` (inclusive), where at least
    `period` price deltas (period + 1 closes) are available to seed the
    initial average gain/loss. From there each value is updated with
    Wilder's smoothing: avg = (prev_avg * (period - 1) + current) / period.
    """
    n = len(closes)
    rsi: list[float | None] = [None] * n
    if n <= period:
        return rsi

    deltas = [closes[i] - closes[i - 1] for i in range(1, n)]
    gains = [d if d > 0 else 0.0 for d in deltas]
    losses = [-d if d < 0 else 0.0 for d in deltas]

    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    rsi[period] = _rsi_from_averages(avg_gain, avg_loss)

    for i in range(period, len(deltas)):
        avg_gain = (avg_gain * (period - 1) + gains[i]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i]) / period
        rsi[i + 1] = _rsi_from_averages(avg_gain, avg_loss)

    return rsi


def _rsi_from_averages(avg_gain: float, avg_loss: float) -> float:
    if avg_gain == 0 and avg_loss == 0:
        return 50.0
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return 100.0 - (100.0 / (1.0 + rs))
