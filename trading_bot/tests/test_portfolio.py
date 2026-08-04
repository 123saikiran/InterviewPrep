from datetime import datetime, timedelta, timezone

from trading_bot.portfolio import SimulatedPortfolio, apply_signal
from trading_bot.strategy import Signal

T0 = datetime(2024, 1, 1, tzinfo=timezone.utc)


def test_hold_signal_is_a_no_op():
    portfolio = SimulatedPortfolio(starting_cash=1000.0)
    fill = apply_signal(portfolio, Signal.HOLD, T0, price=100.0, position_size_pct=1.0, fee_rate=0.0)
    assert fill is None
    assert portfolio.cash == 1000.0
    assert not portfolio.has_open_position()


def test_buy_spends_cash_net_of_fee_and_opens_position():
    portfolio = SimulatedPortfolio(starting_cash=1000.0)

    fill = apply_signal(portfolio, Signal.BUY, T0, price=100.0, position_size_pct=1.0, fee_rate=0.01)

    assert fill.side == "BUY"
    assert fill.fee == 1000.0 * 0.01  # 10.0
    assert fill.quantity == (1000.0 - 10.0) / 100.0  # 9.9
    assert portfolio.cash == 0.0
    assert portfolio.has_open_position()
    assert portfolio.position.quantity == fill.quantity
    assert portfolio.position.avg_entry_price == 100.0


def test_buy_respects_position_size_pct():
    portfolio = SimulatedPortfolio(starting_cash=1000.0)

    apply_signal(portfolio, Signal.BUY, T0, price=100.0, position_size_pct=0.5, fee_rate=0.0)

    assert portfolio.cash == 500.0
    assert portfolio.position.quantity == 5.0


def test_buy_is_noop_when_already_holding():
    portfolio = SimulatedPortfolio(starting_cash=1000.0)
    apply_signal(portfolio, Signal.BUY, T0, price=100.0, position_size_pct=1.0, fee_rate=0.0)

    second = apply_signal(portfolio, Signal.BUY, T0, price=50.0, position_size_pct=1.0, fee_rate=0.0)

    assert second is None
    assert portfolio.position.avg_entry_price == 100.0  # unchanged


def test_sell_liquidates_full_position_and_realizes_pnl():
    portfolio = SimulatedPortfolio(starting_cash=1000.0)
    apply_signal(portfolio, Signal.BUY, T0, price=100.0, position_size_pct=1.0, fee_rate=0.0)
    t1 = T0 + timedelta(hours=1)

    fill = apply_signal(portfolio, Signal.SELL, t1, price=120.0, position_size_pct=1.0, fee_rate=0.0)

    assert fill.side == "SELL"
    assert fill.quantity == 10.0
    assert portfolio.cash == 1200.0
    assert not portfolio.has_open_position()
    assert fill.realized_pnl == 200.0  # bought 10 @100=1000, sold 10 @120=1200


def test_sell_is_noop_when_flat():
    portfolio = SimulatedPortfolio(starting_cash=1000.0)
    fill = apply_signal(portfolio, Signal.SELL, T0, price=100.0, position_size_pct=1.0, fee_rate=0.0)
    assert fill is None
    assert portfolio.cash == 1000.0


def test_mark_to_market_appends_equity_curve():
    portfolio = SimulatedPortfolio(starting_cash=1000.0)
    apply_signal(portfolio, Signal.BUY, T0, price=100.0, position_size_pct=1.0, fee_rate=0.0)

    equity = portfolio.mark_to_market(T0, price=150.0)

    assert equity == 1500.0  # 0 cash + 10 qty * 150
    assert portfolio.equity_curve == [(T0, 1500.0)]


def test_summary_computes_return_trades_win_rate_and_drawdown():
    portfolio = SimulatedPortfolio(starting_cash=1000.0)
    t1 = T0 + timedelta(hours=1)
    t2 = T0 + timedelta(hours=2)
    t3 = T0 + timedelta(hours=3)
    t4 = T0 + timedelta(hours=4)

    # Round trip 1: buy @100, sell @120 -> win
    apply_signal(portfolio, Signal.BUY, T0, price=100.0, position_size_pct=1.0, fee_rate=0.0)
    portfolio.mark_to_market(T0, 100.0)
    apply_signal(portfolio, Signal.SELL, t1, price=120.0, position_size_pct=1.0, fee_rate=0.0)
    portfolio.mark_to_market(t1, 120.0)  # equity 1200, new peak

    # Round trip 2: buy @120, sell @90 -> loss, and a drawdown from the 1200 peak
    apply_signal(portfolio, Signal.BUY, t2, price=120.0, position_size_pct=1.0, fee_rate=0.0)
    portfolio.mark_to_market(t2, 120.0)
    apply_signal(portfolio, Signal.SELL, t3, price=90.0, position_size_pct=1.0, fee_rate=0.0)
    portfolio.mark_to_market(t3, 900.0)  # final equity after losing trade

    summary = portfolio.summary()

    assert summary.starting_cash == 1000.0
    assert summary.final_equity == 900.0
    assert summary.total_return_pct == -10.0
    assert summary.num_trades == 2
    assert summary.win_rate_pct == 50.0
    # peak 1200 -> trough 900 = 25% drawdown
    assert round(summary.max_drawdown_pct, 4) == 25.0


def test_summary_with_no_activity_returns_flat_baseline():
    portfolio = SimulatedPortfolio(starting_cash=1000.0)
    summary = portfolio.summary()

    assert summary.final_equity == 1000.0
    assert summary.total_return_pct == 0.0
    assert summary.num_trades == 0
    assert summary.win_rate_pct == 0.0
    assert summary.max_drawdown_pct == 0.0
