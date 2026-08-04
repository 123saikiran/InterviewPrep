from trading_bot.indicators import compute_rsi


def test_returns_none_when_not_enough_data():
    closes = [1.0, 2.0, 3.0]
    rsi = compute_rsi(closes, period=14)
    assert rsi == [None, None, None]


def test_warmup_period_is_all_none():
    closes = list(range(1, 20))  # 19 closes, period 14 -> first 14 entries None
    rsi = compute_rsi([float(c) for c in closes], period=14)
    assert rsi[:14] == [None] * 14
    assert rsi[14] is not None


def test_output_aligned_to_input_length():
    closes = [float(c) for c in range(1, 30)]
    rsi = compute_rsi(closes, period=14)
    assert len(rsi) == len(closes)


def test_strictly_increasing_prices_give_rsi_100():
    closes = [float(c) for c in range(1, 25)]
    rsi = compute_rsi(closes, period=14)
    valid = [v for v in rsi if v is not None]
    assert all(v == 100.0 for v in valid)


def test_strictly_decreasing_prices_give_rsi_0():
    closes = [float(c) for c in range(25, 1, -1)]
    rsi = compute_rsi(closes, period=14)
    valid = [v for v in rsi if v is not None]
    assert all(v == 0.0 for v in valid)


def test_flat_prices_give_rsi_50():
    closes = [100.0] * 20
    rsi = compute_rsi(closes, period=14)
    valid = [v for v in rsi if v is not None]
    assert all(v == 50.0 for v in valid)


def test_hand_computed_short_sequence():
    # period=2, closes = [1, 2, 1, 2, 3]
    # deltas: +1, -1, +1, +1
    # seed avg_gain=(1+0)/2=0.5, avg_loss=(0+1)/2=0.5 -> RSI=50.0 at index 2
    # step i=2: avg_gain=(0.5+1)/2=0.75, avg_loss=(0.5+0)/2=0.25 -> RSI=75.0 at index 3
    # step i=3: avg_gain=(0.75+1)/2=0.875, avg_loss=(0.25+0)/2=0.125 -> RSI=87.5 at index 4
    closes = [1.0, 2.0, 1.0, 2.0, 3.0]
    rsi = compute_rsi(closes, period=2)
    assert rsi[0] is None
    assert rsi[1] is None
    assert rsi[2] == 50.0
    assert rsi[3] == 75.0
    assert rsi[4] == 87.5
