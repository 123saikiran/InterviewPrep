from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from .audit import build_audit_summary
from .database import get_session, init_db
from .models import CancelEvent, Subscription, SubscriptionStatus
from .providers import GENERIC_CANCEL_INSTRUCTIONS, lookup_provider
from .schemas import (
    AuditSummary,
    CancelResponse,
    SubscriptionCreate,
    SubscriptionOut,
    SubscriptionUpdate,
)
from .serializers import to_subscription_out

STATIC_DIR = Path(__file__).resolve().parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Subscription Audit & One-Tap Cancel", lifespan=lifespan)


def get_db():
    db = get_session()
    try:
        yield db
    finally:
        db.close()


def _get_or_404(db: Session, sub_id: int) -> Subscription:
    sub = db.get(Subscription, sub_id)
    if sub is None:
        raise HTTPException(status_code=404, detail="Subscription not found")
    return sub


@app.post("/api/subscriptions", response_model=SubscriptionOut, status_code=201)
def create_subscription(payload: SubscriptionCreate, db: Session = Depends(get_db)):
    data = payload.model_dump()

    if not data.get("cancel_url") and not data.get("cancel_instructions"):
        provider = lookup_provider(data["name"])
        if provider:
            data["cancel_url"] = data["cancel_url"] or provider.cancel_url or None
            data["cancel_instructions"] = data["cancel_instructions"] or provider.cancel_instructions
            if data.get("category") in (None, "", "other"):
                data["category"] = provider.category

    sub = Subscription(**data)
    db.add(sub)
    db.commit()
    db.refresh(sub)
    return to_subscription_out(sub)


@app.get("/api/subscriptions", response_model=list[SubscriptionOut])
def list_subscriptions(db: Session = Depends(get_db)):
    subs = db.query(Subscription).order_by(Subscription.created_at.desc()).all()
    return [to_subscription_out(s) for s in subs]


@app.get("/api/subscriptions/{sub_id}", response_model=SubscriptionOut)
def get_subscription(sub_id: int, db: Session = Depends(get_db)):
    return to_subscription_out(_get_or_404(db, sub_id))


@app.patch("/api/subscriptions/{sub_id}", response_model=SubscriptionOut)
def update_subscription(sub_id: int, payload: SubscriptionUpdate, db: Session = Depends(get_db)):
    sub = _get_or_404(db, sub_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(sub, field, value)
    db.commit()
    db.refresh(sub)
    return to_subscription_out(sub)


@app.delete("/api/subscriptions/{sub_id}", status_code=204)
def delete_subscription(sub_id: int, db: Session = Depends(get_db)):
    sub = _get_or_404(db, sub_id)
    db.delete(sub)
    db.commit()
    return None


@app.post("/api/subscriptions/{sub_id}/cancel", response_model=CancelResponse)
def request_cancel(sub_id: int, db: Session = Depends(get_db)):
    """One-tap cancel: marks the subscription as cancel-requested and returns
    the provider's cancel link/steps so the user can finish cancelling there
    (most providers don't expose a public API for this)."""
    sub = _get_or_404(db, sub_id)
    if sub.status == SubscriptionStatus.CANCELLED:
        raise HTTPException(status_code=400, detail="Subscription is already cancelled")

    sub.status = SubscriptionStatus.CANCEL_REQUESTED
    sub.cancel_requested_at = datetime.utcnow()
    db.add(CancelEvent(subscription_id=sub.id, action="requested"))
    db.commit()
    db.refresh(sub)

    return CancelResponse(
        subscription=to_subscription_out(sub),
        cancel_url=sub.cancel_url,
        cancel_instructions=sub.cancel_instructions or GENERIC_CANCEL_INSTRUCTIONS,
    )


@app.post("/api/subscriptions/{sub_id}/confirm-cancelled", response_model=SubscriptionOut)
def confirm_cancelled(sub_id: int, db: Session = Depends(get_db)):
    """User confirms they completed cancellation on the provider's site."""
    sub = _get_or_404(db, sub_id)
    sub.status = SubscriptionStatus.CANCELLED
    sub.cancelled_at = datetime.utcnow()
    db.add(CancelEvent(subscription_id=sub.id, action="confirmed"))
    db.commit()
    db.refresh(sub)
    return to_subscription_out(sub)


@app.post("/api/subscriptions/{sub_id}/reactivate", response_model=SubscriptionOut)
def reactivate_subscription(sub_id: int, db: Session = Depends(get_db)):
    """Undo a cancel request/confirmation (e.g. user changed their mind)."""
    sub = _get_or_404(db, sub_id)
    sub.status = SubscriptionStatus.ACTIVE
    sub.cancel_requested_at = None
    sub.cancelled_at = None
    db.add(CancelEvent(subscription_id=sub.id, action="reopened"))
    db.commit()
    db.refresh(sub)
    return to_subscription_out(sub)


@app.get("/api/audit", response_model=AuditSummary)
def audit(db: Session = Depends(get_db)):
    subs = db.query(Subscription).all()
    return build_audit_summary(subs)


if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    @app.get("/")
    def index():
        return FileResponse(str(STATIC_DIR / "index.html"))
