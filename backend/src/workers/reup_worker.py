"""
Reup Worker - Polls Facebook for new posts and creates pending reup posts
"""
from celery import shared_task
import logging

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def poll_facebook_posts(self):
    """
    Poll Facebook Graph API for new posts from configured pages
    Creates pending_posts for posts older than delayMinutes
    Will be implemented in Step 5
    """
    logger.info("Poll Facebook posts task started")
    return {"status": "pending_implementation"}
