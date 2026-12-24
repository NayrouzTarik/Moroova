from typing import Any

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, Field
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database.models import Customer, CustomerPreference, MemoryEntry
from app.infrastructure.database.session import get_db_session
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.models import User

router = APIRouter(prefix="/customers/me", tags=["Customers & Memory"])


class PreferencesUpdateRequest(BaseModel):
    primary_language: str | None = Field(default=None, max_length=10)
    preferred_currency: str | None = Field(default=None, min_length=3, max_length=3)
    budget_tier: str | None = Field(default=None, max_length=32)
    accommodation_styles: list[str] | None = None
    interests: list[str] | None = None
    dietary_restrictions: list[str] | None = None
    accessibility_needs: list[str] | None = None


async def _get_or_create_customer(db: AsyncSession, user: User) -> Customer:
    res = await db.execute(select(Customer).where(Customer.user_id == user.id))
    customer = res.scalar_one_or_none()
    if customer is None:
        customer = Customer(user_id=user.id, primary_language=user.preferred_language)
        db.add(customer)
        await db.flush()
    return customer


@router.get("/memory")
async def get_my_memory(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    customer = await _get_or_create_customer(db, user)
    pref_res = await db.execute(
        select(CustomerPreference).where(CustomerPreference.customer_id == customer.id)
    )
    pref = pref_res.scalar_one_or_none()
    mem_res = await db.execute(
        select(MemoryEntry).where(MemoryEntry.customer_id == customer.id)
    )
    entries = [
        {
            "id": str(e.id),
            "scope": e.scope,
            "key": e.key,
            "value": e.value_json,
            "source": e.source,
            "confidence": float(e.confidence),
            "updated_at": e.updated_at.isoformat(),
        }
        for e in mem_res.scalars().all()
    ]
    return {
        "customer_id": str(customer.id),
        "primary_language": customer.primary_language,
        "preferred_currency": customer.preferred_currency,
        "preferences": {
            "budget_tier": pref.budget_tier if pref else None,
            "accommodation_styles": pref.accommodation_styles if pref else [],
            "interests": pref.interests if pref else [],
            "dietary_restrictions": pref.dietary_restrictions if pref else [],
            "accessibility_needs": pref.accessibility_needs if pref else [],
        },
        "memory_entries": entries,
    }


@router.patch("/preferences")
async def update_my_preferences(
    payload: PreferencesUpdateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    customer = await _get_or_create_customer(db, user)
    if payload.primary_language is not None:
        customer.primary_language = payload.primary_language
    if payload.preferred_currency is not None:
        customer.preferred_currency = payload.preferred_currency.upper()

    pref_res = await db.execute(
        select(CustomerPreference).where(CustomerPreference.customer_id == customer.id)
    )
    pref = pref_res.scalar_one_or_none()
    if pref is None:
        pref = CustomerPreference(customer_id=customer.id)
        db.add(pref)

    for field_name in (
        "budget_tier",
        "accommodation_styles",
        "interests",
        "dietary_restrictions",
        "accessibility_needs",
    ):
        val = getattr(payload, field_name)
        if val is not None:
            setattr(pref, field_name, val)

    await db.commit()
    return await get_my_memory(user=user, db=db)


@router.delete("/memory", status_code=204)
async def delete_my_memory(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> Response:
    customer = await _get_or_create_customer(db, user)
    await db.execute(delete(MemoryEntry).where(MemoryEntry.customer_id == customer.id))
    await db.execute(delete(CustomerPreference).where(CustomerPreference.customer_id == customer.id))
    await db.commit()
    return Response(status_code=204)
