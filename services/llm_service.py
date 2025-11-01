import logging
from typing import List
import httpx

logger = logging.getLogger(__name__)


class LLMService:
    """
    Service for generating answers using Ollama language models.
    """

    def __init__(self, ollama_url: str, model_name: str):
        """
        Initialize the LLMService.
        """
        self.ollama_url = ollama_url
        self.model_name = model_name
        self.base_url = ollama_url
        self.timeout = httpx.Timeout(120)

    async def generate_answer(self, question: str, context_docs: List[str]) -> str:
        """
        Generate an answer to the question based on provided context documents.
        """
        if not question or not question.strip():
            logger.warning("Empty question provided for answer generation")
            raise ValueError("Question cannot be empty for answer generation")

        if context_docs and len(context_docs) > 0:
            context_text = "\n\n".join(
                [f"Document {i+1}:\n{doc}" for i, doc in enumerate(context_docs)]
            )

            prompt = f"""You are a helpful assistant. Answer the question based on the following context.

Context:
{context_text}

Question: {question}

Answer:"""
        else:
            prompt = f"""You are a helpful assistant. Please answer the following question to the best of your ability.

Question: {question}

Answer:"""

        endpoint = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
        }

        logger.debug(
            f"Generating answer for question (length={len(question)}) with "
            f"{len(context_docs)} context documents"
        )

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(endpoint, json=payload)
                response.raise_for_status()

                response_data = response.json()
                answer = response_data.get("response", "").strip()

                if not answer:
                    raise Exception("Ollama returned empty response")

                logger.debug(f"Answer generated successfully (length={len(answer)})")
                return answer

        except httpx.TimeoutException as e:
            logger.error(f"Timeout while generating answer: error={e}")
            raise Exception(
                f"Ollama generation timeout: Request took longer than {self.timeout.read}s"
            ) from e

        except httpx.HTTPStatusError as e:
            logger.error(
                f"HTTP error while generating answer: status_code={e.response.status_code}, "
                f"error={e}"
            )
            raise Exception(
                f"Ollama generate API error: {e.response.status_code} - {e.response.text}"
            ) from e

        except httpx.RequestError as e:
            logger.error(f"Request error while generating answer: error={e}")
            raise Exception(
                f"Ollama connection error: {str(e)}. Is Ollama running at {self.base_url}?"
            ) from e

        except KeyError as e:
            logger.error(f"Unexpected response format from Ollama: error={e}")
            raise Exception(
                f"Invalid response from Ollama generate API: {str(e)}"
            ) from e

        except Exception as e:
            logger.error(f"Unexpected error while generating answer: error={e}")
            raise Exception(f"Unexpected error generating answer: {str(e)}") from e
