"""
Zalo OA API Service
Wrapper around Zalo OA REST API
"""
import httpx
from src.config import settings
import logging

logger = logging.getLogger(__name__)


class ZaloService:
    """Service for interacting with Zalo OA API"""
    
    BASE_URL = "https://openapi.zaloapi.com"
    
    def __init__(self):
        self.timeout = settings.ZALO_API_TIMEOUT
    
    async def send_message(self, conversation_id: str, message: str):
        """Send a message to Zalo conversation"""
        # To be implemented in Step 10
        pass
    
    async def get_conversation_info(self, conversation_id: str):
        """Get conversation information"""
        # To be implemented in Step 9
        pass
    
    async def verify_webhook_signature(self, signature: str, body: str) -> bool:
        """Verify Zalo webhook signature using HMAC-SHA256"""
        # To be implemented in Step 9
        pass
