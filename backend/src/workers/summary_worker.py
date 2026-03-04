"""
Summary Worker - Summarizes Zalo messages using AI
"""
from celery import shared_task
import logging

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def process_all_summaries(self):
    """
    Process summaries for all active Zalo conversations
    Called at: 11:00, 16:00, 21:00
    Will be implemented in Step 10
    """
    logger.info("Processing Zalo summaries for all conversations")
    return {"status": "pending_implementation"}


@shared_task(bind=True, max_retries=3)
def summarize_conversation(self, conversation_id: str):
    """
    Summarize unsummarized messages for a specific conversation
    Will be implemented in Step 10
    """
    logger.info(f"Summarizing conversation {conversation_id}")
    return {"status": "pending_implementation"}


@shared_task(bind=True, max_retries=3)
def process_file_summary(self, file_id: str, file_type: str):
    """
    Process PDF/DOCX file summarization on demand
    Will be implemented in Step 11
    """
    logger.info(f"Processing file {file_id} of type {file_type}")
    return {"status": "pending_implementation"}
