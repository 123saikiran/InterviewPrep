from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

from .models import BillingCycle, SubscriptionStatus


class SubscriptionCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    category: str = "other"
    cost: float = Field(gt=0)
    billing_cycle: BillingCycle = BillingCycle.MONTHLY
    next_billing_date: date | None = None
    last_used_date: date | None = None
    cancel_url: str | None = None
    cancel_instructions: str | None = None
    notes: str | None = None


class SubscriptionUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    category: str | None = None
    cost: float | None = Field(default=None, gt=0)
    billing_cycle: BillingCycle | None = None
    next_billing_date: date | None = None
    last_used_date: date | None = None
    cancel_url: str | None = None
    cancel_instructions: str | None = None
    notes: str | None = None


class SubscriptionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    category: str
    cost: float
    billing_cycle: BillingCycle
    monthly_cost: float
    yearly_cost: float
    next_billing_date: date | None
    last_used_date: date | None
    status: SubscriptionStatus
    cancel_url: str | None
    cancel_instructions: str | None
    notes: str | None
    cancel_requested_at: datetime | None
    cancelled_at: datetime | None
    created_at: datetime
    is_renewing_soon: bool
    is_stale: bool


class CancelResponse(BaseModel):
    subscription: SubscriptionOut
    cancel_url: str | None
    cancel_instructions: str


class CategoryBreakdown(BaseModel):
    category: str
    monthly_cost: float
    yearly_cost: float
    count: int


class AuditSummary(BaseModel):
    total_active: int
    total_monthly_cost: float
    total_yearly_cost: float
    renewing_soon: list[SubscriptionOut]
    stale: list[SubscriptionOut]
    by_category: list[CategoryBreakdown]
    potential_monthly_savings: float
