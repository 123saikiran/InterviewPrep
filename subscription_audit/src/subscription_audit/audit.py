from datetime import date, timedelta

from .models import CYCLE_PERIODS_PER_YEAR, Subscription, SubscriptionStatus
from .schemas import AuditSummary, CategoryBreakdown

RENEWING_SOON_DAYS = 7
STALE_DAYS = 60


def yearly_cost(sub: Subscription) -> float:
    return sub.cost * CYCLE_PERIODS_PER_YEAR[sub.billing_cycle]


def monthly_cost(sub: Subscription) -> float:
    return yearly_cost(sub) / 12


def is_renewing_soon(sub: Subscription, today: date | None = None) -> bool:
    if sub.status != SubscriptionStatus.ACTIVE or sub.next_billing_date is None:
        return False
    today = today or date.today()
    return 0 <= (sub.next_billing_date - today).days <= RENEWING_SOON_DAYS


def is_stale(sub: Subscription, today: date | None = None) -> bool:
    """A subscription is 'stale' if it's active and hasn't been used recently
    (or usage was never recorded), making it a good cancellation candidate."""
    if sub.status != SubscriptionStatus.ACTIVE:
        return False
    today = today or date.today()
    if sub.last_used_date is None:
        return True
    return (today - sub.last_used_date).days > STALE_DAYS


def build_audit_summary(subscriptions: list[Subscription], today: date | None = None) -> AuditSummary:
    today = today or date.today()
    active = [s for s in subscriptions if s.status == SubscriptionStatus.ACTIVE]

    total_monthly = sum(monthly_cost(s) for s in active)
    total_yearly = sum(yearly_cost(s) for s in active)

    renewing_soon = [s for s in active if is_renewing_soon(s, today)]
    stale = [s for s in active if is_stale(s, today)]

    by_category: dict[str, list[Subscription]] = {}
    for s in active:
        by_category.setdefault(s.category, []).append(s)

    category_breakdown = [
        CategoryBreakdown(
            category=cat,
            monthly_cost=round(sum(monthly_cost(s) for s in subs), 2),
            yearly_cost=round(sum(yearly_cost(s) for s in subs), 2),
            count=len(subs),
        )
        for cat, subs in sorted(by_category.items(), key=lambda kv: -sum(monthly_cost(s) for s in kv[1]))
    ]

    potential_savings = sum(monthly_cost(s) for s in stale)

    from .serializers import to_subscription_out

    return AuditSummary(
        total_active=len(active),
        total_monthly_cost=round(total_monthly, 2),
        total_yearly_cost=round(total_yearly, 2),
        renewing_soon=[to_subscription_out(s, today) for s in renewing_soon],
        stale=[to_subscription_out(s, today) for s in stale],
        by_category=category_breakdown,
        potential_monthly_savings=round(potential_savings, 2),
    )
