from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.infrastructure.database.models import (
    Conversation,
    Customer,
    CustomerPreference,
    HumanHandoff,
    Message,
)
from app.infrastructure.database.session import get_db_session
from app.modules.agent.memory import ConversationMemory, PersistentPreferences
from app.modules.agent.orchestrator import ConciergeOrchestrator, cancellation_registry
from app.modules.agent.tools.domain_tools import build_default_tool_registry
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.models import User
from app.modules.channels.base import NormalizedChannelEvent
from app.modules.conversations.schemas import (
    ConversationResponse,
    CreateConversationRequest,
    MessageResponse,
    SendMessageRequest,
    SendMessageResponse,
)

router = APIRouter(prefix="/conversations", tags=["Conversations & Concierge"])
orchestrator = ConciergeOrchestrator()


async def _get_or_create_customer(db: AsyncSession, user: User) -> Customer:
    res = await db.execute(select(Customer).where(Customer.user_id == user.id))
    customer = res.scalar_one_or_none()
    if customer is None:
        customer = Customer(user_id=user.id, primary_language=user.preferred_language)
        db.add(customer)
        await db.flush()
    return customer


@router.post("", response_model=ConversationResponse, status_code=201)
async def create_conversation(
    payload: CreateConversationRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> ConversationResponse:
    customer = await _get_or_create_customer(db, user)
    convo = Conversation(
        customer_id=customer.id,
        primary_channel=payload.channel.value,
        language=payload.language,
    )
    db.add(convo)
    await db.commit()
    await db.refresh(convo)
    return ConversationResponse(
        id=convo.id,
        customer_id=convo.customer_id,
        primary_channel=convo.primary_channel,
        language=convo.language,
        status=convo.status,
        human_handoff_active=convo.human_handoff_active,
        created_at=convo.created_at,
    )


@router.get("", response_model=list[ConversationResponse])
async def list_conversations(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> list[ConversationResponse]:
    customer = await _get_or_create_customer(db, user)
    res = await db.execute(
        select(Conversation)
        .where(Conversation.customer_id == customer.id, Conversation.deleted_at.is_(None))
        .order_by(Conversation.updated_at.desc())
    )
    return [
        ConversationResponse(
            id=c.id,
            customer_id=c.customer_id,
            primary_channel=c.primary_channel,
            language=c.language,
            status=c.status,
            human_handoff_active=c.human_handoff_active,
            created_at=c.created_at,
        )
        for c in res.scalars().all()
    ]


@router.get("/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> ConversationResponse:
    customer = await _get_or_create_customer(db, user)
    res = await db.execute(
        select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.customer_id == customer.id,
            Conversation.deleted_at.is_(None),
        )
    )
    convo = res.scalar_one_or_none()
    if convo is None:
        raise AppError("conversation_not_found", "Conversation not found.", status_code=404)
    return ConversationResponse(
        id=convo.id,
        customer_id=convo.customer_id,
        primary_channel=convo.primary_channel,
        language=convo.language,
        status=convo.status,
        human_handoff_active=convo.human_handoff_active,
        created_at=convo.created_at,
    )


@router.delete("/{conversation_id}", status_code=204)
async def delete_conversation(
    conversation_id: UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> Response:
    customer = await _get_or_create_customer(db, user)
    res = await db.execute(
        select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.customer_id == customer.id,
            Conversation.deleted_at.is_(None),
        )
    )
    convo = res.scalar_one_or_none()
    if convo is None:
        raise AppError("conversation_not_found", "Conversation not found.", status_code=404)
    convo.deleted_at = datetime.now(timezone.utc)
    await db.commit()
    return Response(status_code=204)


@router.post("/{conversation_id}/cancel")
async def cancel_conversation_turn(
    conversation_id: UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> dict:
    customer = await _get_or_create_customer(db, user)
    res = await db.execute(
        select(Conversation).where(Conversation.id == conversation_id, Conversation.customer_id == customer.id)
    )
    if res.scalar_one_or_none() is None:
        raise AppError("conversation_not_found", "Conversation not found.", status_code=404)
    cancelled = cancellation_registry.cancel(conversation_id)
    return {"conversation_id": str(conversation_id), "cancelled_active_turn": cancelled}


@router.get("/{conversation_id}/messages", response_model=list[MessageResponse])
async def list_messages(
    conversation_id: UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> list[MessageResponse]:
    customer = await _get_or_create_customer(db, user)
    c_res = await db.execute(
        select(Conversation).where(Conversation.id == conversation_id, Conversation.customer_id == customer.id)
    )
    if c_res.scalar_one_or_none() is None:
        raise AppError("conversation_not_found", "Conversation not found.", status_code=404)

    res = await db.execute(
        select(Message).where(Message.conversation_id == conversation_id).order_by(Message.created_at.asc())
    )
    return [
        MessageResponse(
            id=m.id,
            conversation_id=m.conversation_id,
            sender_type=m.sender_type,
            channel=m.channel,
            content=m.content,
            language=m.language,
            created_at=m.created_at,
        )
        for m in res.scalars().all()
    ]


@router.post("/{conversation_id}/messages", response_model=SendMessageResponse)
async def send_message(
    conversation_id: UUID,
    payload: SendMessageRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> SendMessageResponse:
    customer = await _get_or_create_customer(db, user)
    c_res = await db.execute(
        select(Conversation).where(Conversation.id == conversation_id, Conversation.customer_id == customer.id)
    )
    convo = c_res.scalar_one_or_none()
    if convo is None:
        raise AppError("conversation_not_found", "Conversation not found.", status_code=404)

    lang = payload.language or convo.language
    convo.language = lang

    prefs_res = await db.execute(select(CustomerPreference).where(CustomerPreference.customer_id == customer.id))
    prefs_row = prefs_res.scalar_one_or_none()
    prefs = PersistentPreferences(
        budget_tier=prefs_row.budget_tier if prefs_row else None,
        accommodation_styles=list(prefs_row.accommodation_styles) if prefs_row else [],
        interests=list(prefs_row.interests) if prefs_row else [],
        dietary_restrictions=list(prefs_row.dietary_restrictions) if prefs_row else [],
    )

    history_res = await db.execute(
        select(Message).where(Message.conversation_id == convo.id).order_by(Message.created_at.asc())
    )
    memory = ConversationMemory(
        customer_id=customer.id,
        conversation_id=convo.id,
        language=lang,
        human_handoff_active=convo.human_handoff_active,
        preferences=prefs,
    )
    for m in history_res.scalars().all()[-20:]:
        role = "assistant" if m.sender_type == "assistant" else "user"
        memory.append_message(role, m.content)

    customer_msg = Message(
        conversation_id=convo.id,
        sender_type="customer",
        channel=payload.channel.value,
        language=lang,
        content=payload.content,
    )
    db.add(customer_msg)
    await db.flush()

    event = NormalizedChannelEvent(
        customer_id=customer.id,
        conversation_id=convo.id,
        channel=payload.channel,
        language=lang,
        content=payload.content,
    )
    tool_reg = build_default_tool_registry(memory)
    turn = await orchestrator.handle_event(event, memory=memory, tool_registry=tool_reg)

    if turn.escalated_to_human:
        convo.human_handoff_active = True
        if turn.handoff_ticket is not None:
            db.add(
                HumanHandoff(
                    customer_id=customer.id,
                    conversation_id=convo.id,
                    channel=turn.handoff_ticket.channel,
                    reason=turn.handoff_ticket.reason,
                    summary=turn.handoff_ticket.summary,
                    status=turn.handoff_ticket.status,
                    context_snapshot=turn.handoff_ticket.trip_snapshot,
                )
            )

    assistant_msg = Message(
        conversation_id=convo.id,
        sender_type="assistant",
        channel=payload.channel.value,
        language=turn.language,
        content=turn.reply_text,
        metadata_json={"provider": turn.provider_slug, "model": turn.model},
    )
    db.add(assistant_msg)
    await db.commit()
    await db.refresh(customer_msg)
    await db.refresh(assistant_msg)

    return SendMessageResponse(
        customer_message=MessageResponse(
            id=customer_msg.id,
            conversation_id=customer_msg.conversation_id,
            sender_type=customer_msg.sender_type,
            channel=customer_msg.channel,
            content=customer_msg.content,
            language=customer_msg.language,
            created_at=customer_msg.created_at,
        ),
        assistant_message=MessageResponse(
            id=assistant_msg.id,
            conversation_id=assistant_msg.conversation_id,
            sender_type=assistant_msg.sender_type,
            channel=assistant_msg.channel,
            content=assistant_msg.content,
            language=assistant_msg.language,
            created_at=assistant_msg.created_at,
        ),
        escalated_to_human=turn.escalated_to_human,
        provider_slug=turn.provider_slug,
        model=turn.model,
        tool_actions=[{"tool": r.tool_name, "success": r.success, "data": r.data} for r in turn.tool_results],
    )
