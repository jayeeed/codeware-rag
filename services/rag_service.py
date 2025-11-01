import logging
from typing import Dict, List, Optional, Any
from services.embedding_service import EmbeddingService
from services.vector_store_service import VectorStoreService
from services.llm_service import LLMService

logger = logging.getLogger(__name__)


class RAGService:
    """
    Service for orchestrating the RAG (Retrieval-Augmented Generation) pipeline.
    """

    def __init__(
        self,
        embedding_service: EmbeddingService,
        vector_store: VectorStoreService,
        llm_service: LLMService,
        min_similarity_threshold: float = 0.3,
        fallback_message: Optional[str] = None,
    ):
        """
        Initialize the RAGService with required dependencies.
        """
        self.embedding_service = embedding_service
        self.vector_store = vector_store
        self.llm_service = llm_service
        self.min_similarity_threshold = min_similarity_threshold

        self.fallback_message = fallback_message or (
            "I apologize, but I don't have enough information to answer your question. "
            "Please try rephrasing your question or contact our support team for assistance."
        )

    async def get_answer(self, question: str) -> Dict[str, Any]:
        """
        Execute the RAG pipeline to generate an answer for the user question.
        """
        logger.info(f"Starting RAG pipeline for question: {question[:100]}...")

        try:
            logger.debug("Step 1: Generating embedding for user question")
            query_embedding = await self.embedding_service.embed_text(question)
            logger.debug(
                f"Embedding generated successfully (dimension={len(query_embedding)})"
            )

            logger.debug("Step 2: Searching vector store for relevant documents")
            search_results = await self.vector_store.search(
                query_vector=query_embedding, top_k=5
            )
            logger.debug(f"Retrieved {len(search_results)} documents from vector store")

            logger.debug(
                "Step 3: Extracting document texts and sources with similarity filtering"
            )
            context_docs = []
            sources = []
            relevant_count = 0

            for result in search_results:
                text = result.get("text", "")
                source = result.get("source", "")
                score = result.get("score", 0)

                logger.debug(
                    f"Document retrieved: source={source}, score={score:.4f}, "
                    f"text_length={len(text)}"
                )

                if text and score >= self.min_similarity_threshold:
                    context_docs.append(text)
                    if source and source not in sources:
                        sources.append(source)
                    relevant_count += 1
                    logger.debug(
                        f"Document included (score {score:.4f} >= threshold {self.min_similarity_threshold})"
                    )
                elif text:
                    logger.debug(
                        f"Document excluded (score {score:.4f} < threshold {self.min_similarity_threshold})"
                    )

            logger.info(f"Extracted {len(context_docs)} relevant context documents")

            if not context_docs:
                logger.info(
                    "No relevant documents found above similarity threshold, generating contextual sorry message"
                )

                sorry_prompt = f"""You are a helpful assistant. A user asked you a question, but you don't have the specific information in your knowledge base to answer it accurately.

User's Question: {question}

Generate a polite and helpful apology message that:
1. Apologizes for not having the specific information
2. Acknowledges what they were asking about
3. Suggests they contact support or try rephrasing their question
4. Keep it concise (2-3 sentences)

Response:"""

                logger.info(
                    "Generating contextual sorry message with LLM (no relevant documents found)"
                )
                sorry_message = await self.llm_service.generate_answer(sorry_prompt, [])

                response = {
                    "answer": sorry_message,
                    "sources": [],
                    "flow_triggered": False,
                }
                logger.info("RAG pipeline completed with contextual sorry message")
                return response

            logger.debug("Step 5: Generating answer with LLM")
            answer = await self.llm_service.generate_answer(question, context_docs)
            logger.info(f"Answer generated successfully (length={len(answer)})")

            response = {
                "answer": answer,
                "sources": sources,
                "flow_triggered": False,
            }

            logger.info("RAG pipeline completed successfully")
            return response

        except Exception as e:
            logger.error(f"RAG pipeline failed: {str(e)}")
            raise Exception(f"RAG pipeline error: {str(e)}") from e
