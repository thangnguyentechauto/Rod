"""
Facebook Graph API Service
Wrapper around Facebook's REST API
"""
import httpx
from src.config import settings
import logging

logger = logging.getLogger(__name__)


class FacebookService:
    """Service for interacting with Facebook Graph API"""
    
    BASE_URL = f"https://graph.facebook.com/{settings.FACEBOOK_GRAPH_API_VERSION}"
    
    def __init__(self):
        self.timeout = settings.FACEBOOK_API_TIMEOUT
    
    async def get_page_info(self, page_id: str, access_token: str):
        """Get page information from Facebook"""
        # To be implemented in Step 4
        pass
    
    async def get_page_posts(self, page_id: str, access_token: str, limit: int = 25):
        """Get recent posts from a Facebook page"""
        # To be implemented in Step 4
        pass
    
    async def publish_post(self, page_id: str, access_token: str, message: str, link: str = None):
        """Publish a post to Facebook page"""
        # To be implemented in Step 6
        pass
    
    async def get_post_stats(self, post_id: str, access_token: str):
        """Get engagement stats for a post"""
        # To be implemented in Step 6
        pass
