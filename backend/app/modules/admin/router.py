from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.core.logging import trace_id_var
from app.infrastructure.database.models import (
    AIProvider,
    Booking,
    Conversation,
    Customer,
    CustomerPreference,
    HumanHandoff,
    Itinerary,
    Message,
    Supplier,
    Trip,
)
from app.infrastructure.database.session import get_db_session
from app.modules.auth.dependencies import require_permissions
from app.modules.auth.models import AuditLog, User

router = APIRouter(prefix="/admin", tags=["Admin - Operations"])


class SupplierCreateRequest(BaseModel):
    business_name: str = Field(min_length=2, max_length=200)
    city: str = Field(min_length=2, max_length=120)
    country: str = Field(default="MA", min_length=2, max_length=2)
    service_mode: str = Field(default="request_to_book", max_length=32)
    verification_status: str = Field(default="pending", max_length=32)
    contact_email: str | None = Field(default=None, max_length=255)
    contact_phone: str | None = Field(default=None, max_length=32)


class SupplierUpdateRequest(BaseModel):
    business_name: str | None = Field(default=None, min_length=2, max_length=200)
    city: str | None = Field(default=None, min_length=2, max_length=120)
    service_mode: str | None = Field(default=None, max_length=32)
    verification_status: str | None = Field(default=None, max_length=32)
    contact_email: str | None = Field(default=None, max_length=255)
    contact_phone: str | None = Field(default=None, max_length=32)


def _log_admin(
    db: AsyncSession,
    *,
    actor: User,
    action: str,
    resource_type: str,
    resource_id: str | None,
    details: dict[str, Any] | None = None,
) -> None:
    db.add(
        AuditLog(
            actor_user_id=actor.id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            trace_id=trace_id_var.get(),
            details=details or {},
        )
    )


@router.get("/overview")
async def get_admin_overview(
    _user: User = Depends(require_permissions("admin:read")),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    since_7d = datetime.now(timezone.utc) - timedelta(days=7)

    total_customers = int((await db.execute(select(func.count(Customer.id)).where(Customer.deleted_at.is_(None)))).scalar_one())
    new_customers_7d = int(
        (await db.execute(select(func.count(Customer.id)).where(Customer.created_at >= since_7d, Customer.deleted_at.is_(None)))).scalar_one()
    )
    total_conversations = int((await db.execute(select(func.count(Conversation.id)).where(Conversation.deleted_at.is_(None)))).scalar_one())
    active_conversations = int(
        (await db.execute(select(func.count(Conversation.id)).where(Conversation.status == "active", Conversation.deleted_at.is_(None)))).scalar_one()
    )
    pending_handoffs = int(
        (await db.execute(select(func.count(HumanHandoff.id)).where(HumanHandoff.status == "pending"))).scalar_one()
    )
    total_trips = int((await db.execute(select(func.count(Trip.id)).where(Trip.deleted_at.is_(None)))).scalar_one())
    total_itineraries = int((await db.execute(select(func.count(Itinerary.id)))).scalar_one())
    total_bookings = int((await db.execute(select(func.count(Booking.id)).where(Booking.deleted_at.is_(None)))).scalar_one())
    confirmed_bookings = int(
        (await db.execute(select(func.count(Booking.id)).where(Booking.status == "confirmed", Booking.deleted_at.is_(None)))).scalar_one()
    )
    total_suppliers = int((await db.execute(select(func.count(Supplier.id)).where(Supplier.deleted_at.is_(None)))).scalar_one())
    total_providers = int((await db.execute(select(func.count(AIProvider.id)))).scalar_one())
    enabled_providers = int(
        (await db.execute(select(func.count(AIProvider.id)).where(AIProvider.is_enabled.is_(True)))).scalar_one()
    )

    recent_logs_res = await db.execute(select(AuditLog).order_by(desc(AuditLog.created_at)).limit(10))
    recent_activity = [
        {
            "id": str(log.id),
            "action": log.action,
            "resource_type": log.resource_type,
            "resource_id": log.resource_id,
            "trace_id": log.trace_id,
            "created_at": log.created_at.isoformat(),
        }
        for log in recent_logs_res.scalars().all()
    ]

    return {
        "kpis": {
            "total_customers": total_customers,
            "new_customers_7d": new_customers_7d,
            "total_conversations": total_conversations,
            "active_conversations": active_conversations,
            "pending_handoffs": pending_handoffs,
            "total_trips": total_trips,
            "total_itineraries": total_itineraries,
            "total_bookings": total_bookings,
            "confirmed_bookings": confirmed_bookings,
            "total_suppliers": total_suppliers,
            "total_providers": total_providers,
            "enabled_providers": enabled_providers,
        },
        "recent_activity": recent_activity,
    }


@router.get("/customers")
async def list_admin_customers(
    q: str = Query(default="", max_length=120),
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    _user: User = Depends(require_permissions("customers:read")),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    stmt = (
        select(Customer, User)
        .outerjoin(User, Customer.user_id == User.id)
        .where(Customer.deleted_at.is_(None))
    )
    if q.strip():
        like = f"%{q.strip().lower()}%"
        stmt = stmt.where(
            func.lower(func.coalesce(User.email, "")).like(like)
            | func.lower(func.coalesce(User.full_name, "")).like(like)
        )
    total = int((await db.execute(select(func.count()).select_from(stmt.subquery()))).scalar_one())
    rows = (await db.execute(stmt.order_by(desc(Customer.created_at)).limit(limit).offset(offset))).all()

    items = []
    for customer, user in rows:
        trip_count = int((await db.execute(select(func.count(Trip.id)).where(Trip.customer_id == customer.id, Trip.deleted_at.is_(None)))).scalar_one())
        convo_count = int((await db.execute(select(func.count(Conversation.id)).where(Conversation.customer_id == customer.id, Conversation.deleted_at.is_(None)))).scalar_one())
        items.append(
            {
                "id": str(customer.id),
                "full_name": user.full_name if user else "Guest",
                "email": user.email if user else None,
                "primary_language": customer.primary_language,
                "preferred_currency": customer.preferred_currency,
                "trip_count": trip_count,
                "conversation_count": convo_count,
                "created_at": customer.created_at.isoformat(),
            }
        )
    return {"total": total, "limit": limit, "offset": offset, "items": items}


@router.get("/customers/{customer_id}")
async def get_admin_customer(
    customer_id: UUID,
    _user: User = Depends(require_permissions("customers:read")),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    row = (
        await db.execute(
            select(Customer, User)
            .outerjoin(User, Customer.user_id == User.id)
            .where(Customer.id == customer_id, Customer.deleted_at.is_(None))
        )
    ).first()
    if not row:
        raise AppError("customer_not_found", "Customer not found.", status_code=404)
    customer, user = row
    prefs = (await db.execute(select(CustomerPreference).where(CustomerPreference.customer_id == customer.id))).scalar_one_or_none()
    trips = (await db.execute(select(Trip).where(Trip.customer_id == customer.id, Trip.deleted_at.is_(None)).order_by(desc(Trip.created_at)))).scalars().all()
    convos = (await db.execute(select(Conversation).where(Conversation.customer_id == customer.id, Conversation.deleted_at.is_(None)).order_by(desc(Conversation.updated_at)))).scalars().all()
    return {
        "id": str(customer.id),
        "full_name": user.full_name if user else "Guest",
        "email": user.email if user else None,
        "primary_language": customer.primary_language,
        "preferred_currency": customer.preferred_currency,
        "home_country": customer.home_country,
        "travel_profile": customer.travel_profile,
        "created_at": customer.created_at.isoformat(),
        "preferences": {
            "budget_tier": prefs.budget_tier if prefs else None,
            "interests": prefs.interests if prefs else [],
            "accommodation_styles": prefs.accommodation_styles if prefs else [],
        },
        "trips": [
            {"id": str(t.id), "title": t.title, "destination_city": t.destination_city, "status": t.status, "party_size": t.party_size}
            for t in trips
        ],
        "conversations": [
            {"id": str(c.id), "channel": c.primary_channel, "language": c.language, "status": c.status, "human_handoff_active": c.human_handoff_active}
            for c in convos
        ],
    }


@router.get("/conversations")
async def list_admin_conversations(
    channel: str | None = None,
    language: str | None = None,
    handoff_only: bool = False,
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    _user: User = Depends(require_permissions("conversations:read")),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    stmt = (
        select(Conversation, Customer, User)
        .join(Customer, Conversation.customer_id == Customer.id)
        .outerjoin(User, Customer.user_id == User.id)
        .where(Conversation.deleted_at.is_(None))
    )
    if channel:
        stmt = stmt.where(Conversation.primary_channel == channel)
    if language:
        stmt = stmt.where(Conversation.language == language)
    if handoff_only:
        stmt = stmt.where(Conversation.human_handoff_active.is_(True))

    total = int((await db.execute(select(func.count()).select_from(stmt.subquery()))).scalar_one())
    rows = (await db.execute(stmt.order_by(desc(Conversation.updated_at)).limit(limit).offset(offset))).all()
    items = []
    for convo, _customer, user in rows:
        msg_count = int((await db.execute(select(func.count(Message.id)).where(Message.conversation_id == convo.id))).scalar_one())
        items.append(
            {
                "id": str(convo.id),
                "customer_name": user.full_name if user else "Guest",
                "customer_email": user.email if user else None,
                "channel": convo.primary_channel,
                "language": convo.language,
                "status": convo.status,
                "human_handoff_active": convo.human_handoff_active,
                "message_count": msg_count,
                "created_at": convo.created_at.isoformat(),
                "updated_at": convo.updated_at.isoformat(),
            }
        )
    return {"total": total, "limit": limit, "offset": offset, "items": items}


@router.get("/conversations/{conversation_id}")
async def get_admin_conversation(
    conversation_id: UUID,
    _user: User = Depends(require_permissions("conversations:read")),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    convo = (await db.execute(select(Conversation).where(Conversation.id == conversation_id))).scalar_one_or_none()
    if not convo:
        raise AppError("conversation_not_found", "Conversation not found.", status_code=404)
    msgs = (await db.execute(select(Message).where(Message.conversation_id == convo.id).order_by(Message.created_at.asc()))).scalars().all()
    handoffs = (await db.execute(select(HumanHandoff).where(HumanHandoff.conversation_id == convo.id).order_by(desc(HumanHandoff.created_at)))).scalars().all()
    return {
        "id": str(convo.id),
        "customer_id": str(convo.customer_id),
        "channel": convo.primary_channel,
        "language": convo.language,
        "status": convo.status,
        "human_handoff_active": convo.human_handoff_active,
        "messages": [
            {
                "id": str(m.id),
                "sender_type": m.sender_type,
                "channel": m.channel,
                "language": m.language,
                "content": m.content,
                "metadata": m.metadata_json,
                "created_at": m.created_at.isoformat(),
            }
            for m in msgs
        ],
        "handoffs": [
            {"id": str(h.id), "reason": h.reason, "status": h.status, "summary": h.summary, "created_at": h.created_at.isoformat()}
            for h in handoffs
        ],
    }


@router.get("/trips")
async def list_admin_trips(
    status: str | None = None,
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    _user: User = Depends(require_permissions("trips:read")),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    stmt = (
        select(Trip, Customer, User)
        .join(Customer, Trip.customer_id == Customer.id)
        .outerjoin(User, Customer.user_id == User.id)
        .where(Trip.deleted_at.is_(None))
    )
    if status:
        stmt = stmt.where(Trip.status == status)
    total = int((await db.execute(select(func.count()).select_from(stmt.subquery()))).scalar_one())
    rows = (await db.execute(stmt.order_by(desc(Trip.created_at)).limit(limit).offset(offset))).all()
    items = []
    for trip, _customer, user in rows:
        itin_count = int((await db.execute(select(func.count(Itinerary.id)).where(Itinerary.trip_id == trip.id))).scalar_one())
        items.append(
            {
                "id": str(trip.id),
                "title": trip.title,
                "customer_name": user.full_name if user else "Guest",
                "destination_city": trip.destination_city,
                "party_size": trip.party_size,
                "budget_amount": float(trip.budget_amount) if trip.budget_amount is not None else None,
                "currency": trip.currency,
                "status": trip.status,
                "itinerary_count": itin_count,
                "created_at": trip.created_at.isoformat(),
            }
        )
    return {"total": total, "limit": limit, "offset": offset, "items": items}


@router.get("/suppliers")
async def list_admin_suppliers(
    _user: User = Depends(require_permissions("suppliers:read")),
    db: AsyncSession = Depends(get_db_session),
) -> list[dict[str, Any]]:
    rows = (await db.execute(select(Supplier).where(Supplier.deleted_at.is_(None)).order_by(desc(Supplier.created_at)))).scalars().all()
    return [
        {
            "id": str(s.id),
            "business_name": s.business_name,
            "city": s.city,
            "country": s.country,
            "verification_status": s.verification_status,
            "service_mode": s.service_mode,
            "contact_email": s.contact_email,
            "contact_phone": s.contact_phone,
            "created_at": s.created_at.isoformat(),
        }
        for s in rows
    ]


@router.post("/suppliers", status_code=201)
async def create_admin_supplier(
    payload: SupplierCreateRequest,
    user: User = Depends(require_permissions("suppliers:write")),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    supplier = Supplier(
        business_name=payload.business_name.strip(),
        city=payload.city.strip(),
        country=payload.country.upper(),
        service_mode=payload.service_mode,
        verification_status=payload.verification_status,
        contact_email=payload.contact_email,
        contact_phone=payload.contact_phone,
    )
    db.add(supplier)
    await db.flush()
    _log_admin(db, actor=user, action="supplier.create", resource_type="supplier", resource_id=str(supplier.id), details={"business_name": supplier.business_name})
    await db.commit()
    await db.refresh(supplier)
    return {
        "id": str(supplier.id),
        "business_name": supplier.business_name,
        "city": supplier.city,
        "country": supplier.country,
        "verification_status": supplier.verification_status,
        "service_mode": supplier.service_mode,
        "contact_email": supplier.contact_email,
        "contact_phone": supplier.contact_phone,
        "created_at": supplier.created_at.isoformat(),
    }


@router.patch("/suppliers/{supplier_id}")
async def update_admin_supplier(
    supplier_id: UUID,
    payload: SupplierUpdateRequest,
    user: User = Depends(require_permissions("suppliers:write")),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    supplier = (await db.execute(select(Supplier).where(Supplier.id == supplier_id, Supplier.deleted_at.is_(None)))).scalar_one_or_none()
    if not supplier:
        raise AppError("supplier_not_found", "Supplier not found.", status_code=404)
    for field_name in ("business_name", "city", "service_mode", "verification_status", "contact_email", "contact_phone"):
        val = getattr(payload, field_name)
        if val is not None:
            setattr(supplier, field_name, val)
    _log_admin(db, actor=user, action="supplier.update", resource_type="supplier", resource_id=str(supplier.id))
    await db.commit()
    await db.refresh(supplier)
    return {
        "id": str(supplier.id),
        "business_name": supplier.business_name,
        "city": supplier.city,
        "country": supplier.country,
        "verification_status": supplier.verification_status,
        "service_mode": supplier.service_mode,
        "contact_email": supplier.contact_email,
        "contact_phone": supplier.contact_phone,
        "created_at": supplier.created_at.isoformat(),
    }


@router.get("/bookings")
async def list_admin_bookings(
    status: str | None = None,
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    _user: User = Depends(require_permissions("bookings:read")),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    stmt = select(Booking).where(Booking.deleted_at.is_(None))
    if status:
        stmt = stmt.where(Booking.status == status)
    total = int((await db.execute(select(func.count()).select_from(stmt.subquery()))).scalar_one())
    rows = (await db.execute(stmt.order_by(desc(Booking.created_at)).limit(limit).offset(offset))).scalars().all()
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": [
            {
                "id": str(b.id),
                "booking_reference": b.booking_reference,
                "status": b.status,
                "total_amount": float(b.total_amount),
                "currency": b.currency,
                "external_reference": b.external_reference,
                "created_at": b.created_at.isoformat(),
                "updated_at": b.updated_at.isoformat(),
            }
            for b in rows
        ],
    }


@router.get("/analytics")
async def get_admin_analytics(
    _user: User = Depends(require_permissions("analytics:read")),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    by_channel = (
        await db.execute(
            select(Conversation.primary_channel, func.count(Conversation.id))
            .where(Conversation.deleted_at.is_(None))
            .group_by(Conversation.primary_channel)
        )
    ).all()
    by_language = (
        await db.execute(
            select(Conversation.language, func.count(Conversation.id))
            .where(Conversation.deleted_at.is_(None))
            .group_by(Conversation.language)
        )
    ).all()
    by_trip_status = (
        await db.execute(
            select(Trip.status, func.count(Trip.id))
            .where(Trip.deleted_at.is_(None))
            .group_by(Trip.status)
        )
    ).all()
    by_booking_status = (
        await db.execute(
            select(Booking.status, func.count(Booking.id))
            .where(Booking.deleted_at.is_(None))
            .group_by(Booking.status)
        )
    ).all()

    return {
        "measured_only": True,
        "conversations_by_channel": {str(k): int(v) for k, v in by_channel},
        "conversations_by_language": {str(k): int(v) for k, v in by_language},
        "trips_by_status": {str(k): int(v) for k, v in by_trip_status},
        "bookings_by_status": {str(k): int(v) for k, v in by_booking_status},
    }


@router.get("/audit-logs")
async def list_admin_audit_logs(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    _user: User = Depends(require_permissions("audit:read")),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    total = int((await db.execute(select(func.count(AuditLog.id)))).scalar_one())
    rows = (await db.execute(select(AuditLog).order_by(desc(AuditLog.created_at)).limit(limit).offset(offset))).scalars().all()
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": [
            {
                "id": str(r.id),
                "actor_user_id": str(r.actor_user_id) if r.actor_user_id else None,
                "action": r.action,
                "resource_type": r.resource_type,
                "resource_id": r.resource_id,
                "trace_id": r.trace_id,
                "details": r.details,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ],
    }


@router.get("/users")
async def list_admin_users(
    _user: User = Depends(require_permissions("users:read")),
    db: AsyncSession = Depends(get_db_session),
) -> list[dict[str, Any]]:
    rows = (await db.execute(select(User).where(User.deleted_at.is_(None)).order_by(desc(User.created_at)))).scalars().all()
    return [
        {
            "id": str(u.id),
            "email": u.email,
            "full_name": u.full_name,
            "is_active": u.is_active,
            "preferred_language": u.preferred_language,
            "roles": sorted({r.name for r in u.roles}),
            "last_login_at": u.last_login_at.isoformat() if u.last_login_at else None,
            "created_at": u.created_at.isoformat(),
        }
        for u in rows
    ]
