from datetime import date
from decimal import Decimal
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.infrastructure.database.models import Customer, Itinerary, Trip
from app.infrastructure.database.session import get_db_session
from app.modules.agent.planning import TripPlan, TripPlanningEngine
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.models import User

router = APIRouter(prefix="/trips", tags=["Trips & Itineraries"])


class TripCreateRequest(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    destination_city: str | None = Field(default=None, max_length=120)
    start_date: date | None = None
    end_date: date | None = None
    party_size: int = Field(default=1, ge=1, le=50)
    budget_amount: Decimal | None = Field(default=None, ge=0)
    currency: str = Field(default="EUR", min_length=3, max_length=3)


class TripUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=200)
    destination_city: str | None = Field(default=None, max_length=120)
    start_date: date | None = None
    end_date: date | None = None
    party_size: int | None = Field(default=None, ge=1, le=50)
    budget_amount: Decimal | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    status: str | None = Field(default=None, max_length=32)


class GenerateItineraryRequest(BaseModel):
    destinations: list[str] = Field(default_factory=list)
    duration_days: int = Field(default=3, ge=1, le=30)


def _serialize_trip(trip: Trip) -> dict[str, Any]:
    return {
        "id": str(trip.id),
        "customer_id": str(trip.customer_id),
        "title": trip.title,
        "destination_city": trip.destination_city,
        "start_date": trip.start_date.isoformat() if trip.start_date else None,
        "end_date": trip.end_date.isoformat() if trip.end_date else None,
        "party_size": trip.party_size,
        "budget_amount": float(trip.budget_amount) if trip.budget_amount is not None else None,
        "currency": trip.currency,
        "status": trip.status,
    }


async def _get_or_create_customer(db: AsyncSession, user: User) -> Customer:
    res = await db.execute(select(Customer).where(Customer.user_id == user.id))
    customer = res.scalar_one_or_none()
    if customer is None:
        customer = Customer(user_id=user.id, primary_language=user.preferred_language)
        db.add(customer)
        await db.flush()
    return customer


@router.post("", status_code=201)
async def create_trip(
    payload: TripCreateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    customer = await _get_or_create_customer(db, user)
    trip = Trip(
        customer_id=customer.id,
        title=payload.title.strip(),
        destination_city=payload.destination_city,
        start_date=payload.start_date,
        end_date=payload.end_date,
        party_size=payload.party_size,
        budget_amount=payload.budget_amount,
        currency=payload.currency.upper(),
    )
    db.add(trip)
    await db.commit()
    await db.refresh(trip)
    return _serialize_trip(trip)


@router.get("")
async def list_trips(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> list[dict[str, Any]]:
    customer = await _get_or_create_customer(db, user)
    res = await db.execute(
        select(Trip).where(Trip.customer_id == customer.id, Trip.deleted_at.is_(None)).order_by(Trip.created_at.desc())
    )
    return [_serialize_trip(t) for t in res.scalars().all()]


@router.get("/{trip_id}")
async def get_trip(
    trip_id: UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    customer = await _get_or_create_customer(db, user)
    res = await db.execute(
        select(Trip).where(Trip.id == trip_id, Trip.customer_id == customer.id, Trip.deleted_at.is_(None))
    )
    trip = res.scalar_one_or_none()
    if trip is None:
        raise AppError("trip_not_found", "Trip not found.", status_code=404)
    return _serialize_trip(trip)


@router.patch("/{trip_id}")
async def update_trip(
    trip_id: UUID,
    payload: TripUpdateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    customer = await _get_or_create_customer(db, user)
    res = await db.execute(
        select(Trip).where(Trip.id == trip_id, Trip.customer_id == customer.id, Trip.deleted_at.is_(None))
    )
    trip = res.scalar_one_or_none()
    if trip is None:
        raise AppError("trip_not_found", "Trip not found.", status_code=404)

    for field_name in (
        "title",
        "destination_city",
        "start_date",
        "end_date",
        "party_size",
        "budget_amount",
        "status",
    ):
        val = getattr(payload, field_name)
        if val is not None:
            setattr(trip, field_name, val)
    if payload.currency is not None:
        trip.currency = payload.currency.upper()

    await db.commit()
    await db.refresh(trip)
    return _serialize_trip(trip)


@router.post("/{trip_id}/itinerary", status_code=201)
async def create_trip_itinerary(
    trip_id: UUID,
    payload: GenerateItineraryRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    customer = await _get_or_create_customer(db, user)
    res = await db.execute(
        select(Trip).where(Trip.id == trip_id, Trip.customer_id == customer.id, Trip.deleted_at.is_(None))
    )
    trip = res.scalar_one_or_none()
    if trip is None:
        raise AppError("trip_not_found", "Trip not found.", status_code=404)

    destinations = payload.destinations or ([trip.destination_city] if trip.destination_city else ["Marrakech"])
    plan = TripPlan(
        title=trip.title,
        destinations=destinations,
        duration_days=payload.duration_days,
        travelers=trip.party_size,
        budget_amount=float(trip.budget_amount) if trip.budget_amount is not None else None,
        currency=trip.currency,
    )
    days = TripPlanningEngine.build_sample_itinerary(plan)
    days_payload = [d.model_dump() for d in days]

    itinerary = Itinerary(trip_id=trip.id, title=f"{trip.title} — Draft Itinerary", days_json=days_payload)
    db.add(itinerary)
    await db.commit()
    await db.refresh(itinerary)
    return {
        "id": str(itinerary.id),
        "trip_id": str(itinerary.trip_id),
        "title": itinerary.title,
        "version": itinerary.version,
        "days": itinerary.days_json,
        "data_source_note": "curated_phase3_sample — verify live availability before booking",
    }
