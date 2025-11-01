import logging
from typing import List
import httpx

logger = logging.getLogger(__name__)


class EmbeddingService:
    """
    Service for generating text embeddings using Ollama embedding models.
    """

    def __init__(self, ollama_url: str, model_name: str):
        """
        Initialize the EmbeddingService.
        """
        self.ollama_url = ollama_url
        self.model_name = model_name
        self.base_url = ollama_url
        self.timeout = httpx.Timeout(60)
        self._embedding_dimension = None

    async def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding vector for the given text.
        """
        if not text or not text.strip():
            logger.warning("Empty text provided for embedding, returning empty vector")
            raise ValueError("Text cannot be empty for embedding generation")

        endpoint = f"{self.base_url}/api/embeddings"
        payload = {"model": self.model_name, "prompt": text}

        logger.debug(f"Generating embedding for text (length={len(text)})")

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(endpoint, json=payload)
                response.raise_for_status()

                response_data = response.json()
                embedding = response_data.get("embedding", [])

                if not embedding:
                    raise Exception("Ollama returned empty embedding")

                if self._embedding_dimension is None:
                    self._embedding_dimension = len(embedding)

                logger.debug(
                    f"Embedding generated successfully (dimension={len(embedding)})"
                )
                return embedding

        except httpx.TimeoutException as e:
            logger.error(f"Timeout while generating embedding: error={e}")
            raise Exception(
                f"Ollama embedding timeout: Request took longer than {self.timeout.read}s"
            ) from e

        except httpx.HTTPStatusError as e:
            logger.error(
                f"HTTP error while generating embedding: status_code={e.response.status_code}, "
                f"error={e}"
            )
            raise Exception(
                f"Ollama embedding API error: {e.response.status_code} - {e.response.text}"
            ) from e

        except httpx.RequestError as e:
            logger.error(f"Request error while generating embedding: error={e}")
            raise Exception(
                f"Ollama connection error: {str(e)}. Is Ollama running at {self.base_url}?"
            ) from e

        except KeyError as e:
            logger.error(f"Unexpected response format from Ollama: error={e}")
            raise Exception(
                f"Invalid response from Ollama embedding API: {str(e)}"
            ) from e

        except Exception as e:
            logger.error(f"Unexpected error while generating embedding: error={e}")
            raise Exception(f"Unexpected error generating embedding: {str(e)}") from e

    def get_embedding_dimension(self) -> int:
        """
        Get the dimension size of the embedding vectors.
        """
        if self._embedding_dimension is None:
            logger.warning(
                "Embedding dimension not yet determined. Call embed_text() first or "
                "check model documentation."
            )
            raise Exception(
                "Embedding dimension unknown. Generate at least one embedding first."
            )

        return self._embedding_dimension
