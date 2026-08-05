from datetime import date, datetime, timedelta

import pytest

from subscription_audit.audit import (
    build_audit_summary,
    is_renewing_soon,
    is_stale,
    monthly_cost,
    yearly_cost,
)
from subscription_audit.models import BillingCycle, Subscription, SubscriptionStatus


def make_sub(**kwargs) -> Subscription:
    defaults = dict(
        id=1,
        name="Test",
        category="other",
        cost=10.0,
        billing_cycle=BillingCycle.MONTHLY,
        status=SubscriptionStatus.ACTIVE,
        created_at=datetime(2026, 1, 1),
    )
    defaults.update(kwargs)
    return Subscription(**defaults)


def test_yearly_and_monthly_cost_normalization():
    monthly = make_sub(cost=10.0, billing_cycle=BillingCycle.MONTHLY)
    yearly = make_sub(cost=120.0, billing_cycle=BillingCycle.YEARLY)
    weekly = make_sub(cost=5.0, billing_cycle=BillingCycle.WEEKLY)
    quarterly = make_sub(cost=30.0, billing_cycle=BillingCycle.QUARTERLY)

    assert yearly_cost(monthly) == 120.0
    assert monthly_cost(monthly) == 10.0

    assert yearly_cost(yearly) == 120.0
    assert monthly_cost(yearly) == 10.0

    assert yearly_cost(weekly) == 260.0
    assert monthly_cost(weekly) == pytest.approx(260.0 / 12)

    assert yearly_cost(quarterly) == 120.0
    assert monthly_cost(quarterly) == 10.0


def test_is_renewing_soon_within_window():
    today = date(2026, 8, 5)
    soon = make_sub(next_billing_date=today + timedelta(days=3))
    far = make_sub(next_billing_date=today + timedelta(days=30))
    past = make_sub(next_billing_date=today - timedelta(days=1))
    none_date = make_sub(next_billing_date=None)

    assert is_renewing_soon(soon, today) is True
    assert is_renewing_soon(far, today) is False
    assert is_renewing_soon(past, today) is False
    assert is_renewing_soon(none_date, today) is False


def test_is_renewing_soon_ignores_non_active():
    today = date(2026, 8, 5)
    cancelled = make_sub(
        next_billing_date=today + timedelta(days=1), status=SubscriptionStatus.CANCELLED
    )
    assert is_renewing_soon(cancelled, today) is False


def test_is_stale_never_used_flagged():
    sub = make_sub(last_used_date=None)
    assert is_stale(sub, date(2026, 8, 5)) is True


def test_is_stale_recently_used_not_flagged():
    today = date(2026, 8, 5)
    sub = make_sub(last_used_date=today - timedelta(days=10))
    assert is_stale(sub, today) is False


def test_is_stale_old_usage_flagged():
    today = date(2026, 8, 5)
    sub = make_sub(last_used_date=today - timedelta(days=61))
    assert is_stale(sub, today) is True


def test_build_audit_summary_totals_and_categories():
    today = date(2026, 8, 5)
    subs = [
        make_sub(
            id=1,
            name="Netflix",
            category="streaming",
            cost=15.0,
            billing_cycle=BillingCycle.MONTHLY,
            last_used_date=today,
        ),
        make_sub(
            id=2,
            name="Old Gym",
            category="fitness",
            cost=30.0,
            billing_cycle=BillingCycle.MONTHLY,
            last_used_date=today - timedelta(days=200),
        ),
        make_sub(
            id=3,
            name="Cancelled Thing",
            category="other",
            cost=100.0,
            billing_cycle=BillingCycle.MONTHLY,
            status=SubscriptionStatus.CANCELLED,
        ),
    ]

    summary = build_audit_summary(subs, today)

    assert summary.total_active == 2
    assert summary.total_monthly_cost == 45.0
    assert summary.total_yearly_cost == 540.0
    assert len(summary.stale) == 1
    assert summary.stale[0].name == "Old Gym"
    assert summary.potential_monthly_savings == 30.0
    categories = {c.category: c for c in summary.by_category}
    assert "streaming" in categories
    assert "fitness" in categories
    assert "other" not in categories  # cancelled sub excluded
