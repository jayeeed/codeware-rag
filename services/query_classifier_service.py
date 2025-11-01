import logging
from typing import Dict
from services.llm_service import LLMService

logger = logging.getLogger(__name__)


class QueryClassifierService:
    """
    Service for classifying user queries to determine if they need RAG pipeline.
    """

    def __init__(self, llm_service: LLMService):
        """
        Initialize the QueryClassifierService.
        """
        self.llm_service = llm_service

    async def should_use_direct_response(self, query: str) -> bool:
        """
        Use LLM to determine if a query should be answered directly or needs RAG pipeline.
        """
        if not query or not query.strip():
            return True

        decision_prompt = (
            "You are a decision-making assistant. Analyze the user's query "
            "to determine if the query can be answered directly or if it requires searching through documents.\n\n"
            f"User Query: {query}\n\n"
            "Decide if this query:\n"
            "1. DIRECT - Can be answered directly (greetings, chit-chat, general questions about the assistant)\n"
            "2. RAG - Requires searching through documents (specific information about products, services, policies, technical details)\n\n"
            "Consider:\n"
            "- Simple greetings and casual conversation → DIRECT\n"
            "- Questions requiring specific facts, details, or information → RAG\n\n"
            "Respond with ONLY one word: either 'DIRECT' or 'RAG'\n\n"
            "Decision:"
        )

        try:
            decision = await self.llm_service.generate_answer(decision_prompt, [])

            decision = decision.strip().upper()

            use_direct = "DIRECT" in decision

            logger.info(
                f"LLM decision for query '{query[:50]}...': {decision} "
                f"(use_direct={use_direct})"
            )

            return use_direct

        except Exception as e:
            logger.error(f"Error in LLM decision making: {str(e)}")
            return False

    async def generate_direct_response(self, query: str) -> str:
        """
        Generate a direct response using LLM for greetings and chit-chat.

        Args:
            query: User's query

        Returns:
            Generated response text
        """
        direct_prompt = (
            "You are a friendly and helpful assistant. Respond naturally to the user's message.\n\n"
            f"User: {query}\n\n"
            "Assistant:"
        )

        try:
            response = await self.llm_service.generate_answer(direct_prompt, [])

            logger.info(f"Generated direct response (length={len(response)})")

            return response

        except Exception as e:
            logger.error(f"Error generating direct response: {str(e)}")
            return "Hello! How can I help you today?"
