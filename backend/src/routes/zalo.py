"""
Zalo AI Assistant routes and webhooks with RBAC
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
import uuid
import logging

from src.db.database import get_db
from src.models import ZaloConversation, ZaloMessage, SummaryLog
from src.schemas.zalo import (
    ConversationConfigUpdateRequest, SummaryTriggerRequest, SummaryTriggerResponse,
    ZaloConversationListResponse, ZaloConversationResponse, UnsummarizedMessagesResponse,
    SummaryLogsResponse, ZaloStatsResponse, ZaloWebhookPayload, ZaloMessageResponse
)
from src.schemas.auth import TokenData
from src.middlewares.auth import require_viewer, require_editor, require_admin, get_optional_user

logger = logging.getLogger(__name__)

router = APIRouter()
webhook_router = APIRouter()


# Zalo API Routes
@router.get("/conversations", response_model=ZaloConversationListResponse)
async def list_conversations(
    current_user: TokenData = Depends(require_viewer),
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of Zalo conversations
    - Requires: viewer+ role
    """
    try:
        # Get total count
        result = await db.execute(select(func.count(ZaloConversation.id)))
        total = result.scalar() or 0
        
        # Pagination
        offset = (page - 1) * per_page
        result = await db.execute(
            select(ZaloConversation)
            .order_by(ZaloConversation.created_at.desc())
            .offset(offset)
            .limit(per_page)
        )
        conversations = result.scalars().all()
        
        return ZaloConversationListResponse(
            total=total,
            page=page,
            per_page=per_page,
            conversations=[ZaloConversationResponse.model_validate(c) for c in conversations]
        )
    
    except Exception as e:
        logger.error(f"Error listing conversations: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error listing conversations"
        )


@router.get("/conversations/{conversation_id}/messages", response_model=UnsummarizedMessagesResponse)
async def get_unsummarized_messages(
    conversation_id: str,
    current_user: TokenData = Depends(require_viewer),
    db: AsyncSession = Depends(get_db)
):
    """
    Get unsummarized messages in conversation
    - Requires: viewer+ role
    """
    try:
        # Verify conversation exists
        conv_result = await db.execute(
            select(ZaloConversation).where(
                ZaloConversation.conversation_id == conversation_id
            )
        )
        conversation = conv_result.scalars().first()
        
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found"
            )
        
        # Get unsummarized messages
        result = await db.execute(
            select(ZaloMessage).where(
                (ZaloMessage.conversation_id == conversation_id) &
                (ZaloMessage.summarized == False)
            ).order_by(ZaloMessage.received_at.desc())
        )
        messages = result.scalars().all()
        
        return UnsummarizedMessagesResponse(
            conversation_id=conversation_id,
            message_count=len(messages),
            messages=[ZaloMessageResponse.model_validate(m) for m in messages]
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting messages: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error getting messages"
        )


@router.post("/conversations/{conversation_id}/summarize", response_model=SummaryTriggerResponse)
async def trigger_summary(
    conversation_id: str,
    request: SummaryTriggerRequest,
    current_user: TokenData = Depends(require_editor),
    db: AsyncSession = Depends(get_db)
):
    """
    Manually trigger summary for conversation
    - Requires: editor+ role
    """
    try:
        # Verify conversation exists
        conv_result = await db.execute(
            select(ZaloConversation).where(
                ZaloConversation.conversation_id == conversation_id
            )
        )
        conversation = conv_result.scalars().first()
        
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found"
            )
        
        # Get unsummarized messages
        msg_result = await db.execute(
            select(ZaloMessage).where(
                (ZaloMessage.conversation_id == conversation_id) &
                (ZaloMessage.summarized == False)
            )
        )
        messages = msg_result.scalars().all()
        
        if not messages:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No unsummarized messages"
            )
        
        # Create summary log entry
        summary_log = SummaryLog(
            conversation_id=conversation_id,
            message_count=len(messages),
            summary_content="[Summary to be generated by AI service]",
            trigger_type="on_demand"
        )
        db.add(summary_log)
        
        # Mark messages as summarized
        for message in messages:
            message.summarized = True
            message.summary_batch_id = summary_log.batch_id
        
        await db.commit()
        await db.refresh(summary_log)
        
        logger.info(f"Summary triggered for {conversation_id} by {current_user.email}")
        
        return SummaryTriggerResponse(
            message="Summary queued for processing",
            batch_id=str(summary_log.batch_id),
            conversation_id=conversation_id,
            scheduled_for=None
        )
    
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error triggering summary: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error triggering summary"
        )


@router.get("/summary-logs", response_model=SummaryLogsResponse)
async def get_summary_logs(
    current_user: TokenData = Depends(require_viewer),
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    conversation_id: str = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Get history of summary operations
    - Requires: viewer+ role
    """
    try:
        query = select(SummaryLog)
        
        if conversation_id:
            query = query.where(SummaryLog.conversation_id == conversation_id)
        
        # Get total count
        result = await db.execute(query)
        all_logs = result.scalars().all()
        total = len(all_logs)
        
        # Pagination
        offset = (page - 1) * per_page
        
        if conversation_id:
            query = select(SummaryLog).where(
                SummaryLog.conversation_id == conversation_id
            )
        else:
            query = select(SummaryLog)
        
        result = await db.execute(
            query.order_by(SummaryLog.sent_at.desc())
            .offset(offset)
            .limit(per_page)
        )
        logs = result.scalars().all()
        
        from src.schemas.zalo import SummaryLogResponse
        return SummaryLogsResponse(
            total=total,
            page=page,
            per_page=per_page,
            logs=[SummaryLogResponse.model_validate(log) for log in logs]
        )
    
    except Exception as e:
        logger.error(f"Error getting summary logs: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error getting summary logs"
        )


@router.put("/conversations/{conversation_id}/config", response_model=ZaloConversationResponse)
async def update_conversation_config(
    conversation_id: str,
    request: ConversationConfigUpdateRequest,
    current_user: TokenData = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Update conversation configuration
    - Requires: admin role
    """
    try:
        result = await db.execute(
            select(ZaloConversation).where(
                ZaloConversation.conversation_id == conversation_id
            )
        )
        conversation = result.scalars().first()
        
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found"
            )
        
        # Update fields
        if request.name is not None:
            conversation.name = request.name
        if request.summary_enabled is not None:
            conversation.summary_enabled = request.summary_enabled
        if request.schedule_times is not None:
            conversation.schedule_times = request.schedule_times
        
        await db.commit()
        await db.refresh(conversation)
        
        logger.info(f"Conversation config updated: {conversation_id} by {current_user.email}")
        
        return ZaloConversationResponse.model_validate(conversation)
    
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error updating conversation config: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error updating conversation configuration"
        )


# Zalo Webhook (No authentication required)
@webhook_router.post("/zalo")
async def zalo_webhook(
    payload: ZaloWebhookPayload,
    db: AsyncSession = Depends(get_db)
):
    """
    Zalo webhook handler
    - No authentication (webhook from Zalo servers)
    - Receives: message events, file uploads, etc.
    """
    try:
        logger.info(f"Zalo webhook received: {payload.event_type}")
        
        # Handle different event types
        if payload.event_type == "message":
            return {"status": "received"}
        
        elif payload.event_type == "file":
            return {"status": "received"}
        
        else:
            logger.warning(f"Unknown webhook event: {payload.event_type}")
            return {"status": "ok"}
    
    except Exception as e:
        logger.error(f"Error processing webhook: {e}")
        return {"status": "error", "message": str(e)}
