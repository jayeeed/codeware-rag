import logging
from typing import List, Dict, Optional
from qdrant_client import QdrantClient, AsyncQdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, SearchRequest
from qdrant_client.http import models

logger = logging.getLogger(__name__)


class VectorStoreService:
    """Service for managing Qdrant vector database operations."""

    def __init__(
        self,
        host_url: str,
        api_key: str,
        collection_name: str,
        vector_size: int,
    ):
        """
        Initialize VectorStoreService with Qdrant connection parameters.
        """
        self.host_url = host_url
        self.api_key = api_key if api_key else None
        self.collection_name = collection_name
        self.vector_size = vector_size

        self.client = AsyncQdrantClient(
            url=host_url,
            api_key=self.api_key,
            timeout=30,
        )

    async def initialize(self) -> None:
        """
        Initialize the vector store by verifying collection exists.
        """
        try:
            collections = await self.client.get_collections()
            collection_names = [col.name for col in collections.collections]

            if self.collection_name in collection_names:
                logger.info(f"Collection '{self.collection_name}' already exists")
            else:
                logger.info(
                    f"Collection '{self.collection_name}' not found. Creating new collection..."
                )
                await self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=self.vector_size,
                        distance=Distance.COSINE,
                    ),
                )
                logger.info(
                    f"Collection '{self.collection_name}' created successfully with "
                    f"vector size {self.vector_size} and COSINE distance metric"
                )

        except Exception as e:
            logger.error(
                f"Failed to initialize collection '{self.collection_name}': {str(e)}"
            )
            raise

    async def search(
        self, query_vector: List[float], top_k: int = 5
    ) -> List[Dict[str, any]]:
        """
        Perform cosine similarity search against the Qdrant collection.
        """
        try:
            search_results = await self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=top_k,
            )

            results = []
            for hit in search_results:
                result = {
                    "text": hit.payload.get("text", ""),
                    "source": hit.payload.get("source", ""),
                    "score": hit.score,
                }
                results.append(result)

            logger.info(
                f"Retrieved {len(results)} documents from collection '{self.collection_name}'"
            )
            return results

        except Exception as e:
            logger.error(
                f"Failed to search collection '{self.collection_name}': {str(e)}"
            )
            raise
