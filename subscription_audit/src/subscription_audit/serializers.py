from datetime import date

from .audit import is_renewing_soon, is_stale, monthly_cost, yearly_cost
from .models import Subscription
from .schemas import SubscriptionOut


def to_subscription_out(sub: Subscription, today: date | None = None) -> SubscriptionOut:
    return SubscriptionOut(
        id=sub.id,
        name=sub.name,
        category=sub.category,
        cost=sub.cost,
        billing_cycle=sub.billing_cycle,
        monthly_cost=round(monthly_cost(sub), 2),
        yearly_cost=round(yearly_cost(sub), 2),
        next_billing_date=sub.next_billing_date,
        last_used_date=sub.last_used_date,
        status=sub.status,
        cancel_url=sub.cancel_url,
        cancel_instructions=sub.cancel_instructions,
        notes=sub.notes,
        cancel_requested_at=sub.cancel_requested_at,
        cancelled_at=sub.cancelled_at,
        created_at=sub.created_at,
        is_renewing_soon=is_renewing_soon(sub, today),
        is_stale=is_stale(sub, today),
    )
