"""
OpenAI/LLM Service
Wrapper around OpenAI API for message summarization
"""
import httpx
from src.config import settings
import logging

logger = logging.getLogger(__name__)


class AIService:
    """Service for AI-powered summarization"""
    
    def __init__(self):
        self.timeout = settings.OPENAI_API_TIMEOUT
    
    async def summarize_messages(self, messages: list[str]) -> str:
        """
        Summarize a list of messages using OpenAI GPT
        Returns formatted summary
        """
        # To be implemented in Step 10
        pass
    
    async def extract_text_from_file(self, file_path: str) -> str:
        """Extract text from PDF or DOCX file"""
        # To be implemented in Step 11
        pass
    
    async def summarize_document(self, text: str) -> str:
        """Summarize document text"""
        # To be implemented in Step 11
        pass
