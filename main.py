"""
FastAPI application entry point for the multilingual RAG chatbot.
"""

import json
import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path
import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from qdrant_client import AsyncQdrantClient
from api.routes import api_router
from config import settings
import uvicorn


logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


async def verify_ollama_availability() -> bool:
    """
    Verify that Ollama service is available and responsive.
    """
    ollama_url = settings.ollama_host

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{ollama_url}/api/tags")
            response.raise_for_status()

            models_data = response.json()
            available_models = [
                model.get("name", "") for model in models_data.get("models", [])
            ]
            logger.info(f"✓ Ollama service is available")

            embedding_model = settings.ollama_embedding_model
            llm_model = settings.ollama_llm_model

            missing_models = []
            if not any(embedding_model in model for model in available_models):
                missing_models.append(embedding_model)
                logger.warning(f"  ⚠ Embedding model '{embedding_model}' not found")

            if not any(llm_model in model for model in available_models):
                missing_models.append(llm_model)
                logger.warning(f"  ⚠ LLM model '{llm_model}' not found")

            if missing_models:
                logger.warning(
                    f"  Missing models: {', '.join(missing_models)}\n"
                    f"  Install with: ollama pull {' && ollama pull '.join(missing_models)}"
                )
                raise Exception(
                    f"Required Ollama models not found: {', '.join(missing_models)}. "
                    f"Please run: ollama pull {missing_models[0]}"
                )

            logger.info(f"✓ Required Ollama models are available")
            return True

    except httpx.RequestError as e:
        error_msg = (
            f"Failed to connect to Ollama service at {ollama_url}. "
            f"Error: {str(e)}\n"
            f"Please ensure Ollama is running. Start it with: ollama serve"
        )
        logger.error(f"✗ {error_msg}")
        raise Exception(error_msg) from e

    except httpx.HTTPStatusError as e:
        error_msg = f"Ollama service returned error: {e.response.status_code} - {e.response.text}"
        logger.error(f"✗ {error_msg}")
        raise Exception(error_msg) from e

    except Exception as e:
        error_msg = f"Unexpected error verifying Ollama: {str(e)}"
        logger.error(f"✗ {error_msg}")
        raise


async def verify_qdrant_connection() -> bool:
    """
    Verify that Qdrant service is available and accessible.
    """
    qdrant_url = settings.qdrant_host

    try:
        client = AsyncQdrantClient(
            url=settings.qdrant_host,
            api_key=settings.qdrant_api_key if settings.qdrant_api_key else None,
            timeout=10,
        )

        collections = await client.get_collections()
        collection_names = [col.name for col in collections.collections]

        logger.info(f"✓ Qdrant service is available")

        if settings.qdrant_collection_name in collection_names:
            logger.info(
                f"✓ Target collection '{settings.qdrant_collection_name}' exists"
            )
        else:
            logger.info(
                f"  Collection '{settings.qdrant_collection_name}' will be created on first use"
            )

        await client.close()
        return True

    except Exception as e:
        error_msg = (
            f"Failed to connect to Qdrant service at {qdrant_url}. "
            f"Error: {str(e)}\n"
        )
        if qdrant_url.startswith(("http://localhost", "http://127.0.0.1")):
            error_msg += "Please ensure Qdrant is running. Start it with: docker run -p 6333:6333 qdrant/qdrant"
        else:
            error_msg += "Please verify your Qdrant URL and API key are correct."

        logger.error(f"✗ {error_msg}")
        raise Exception(error_msg) from e


def verify_flow_config() -> bool:
    """
    Verify that flow configuration file exists and is readable.
    """
    logger.info(f"Verifying flow configuration at {settings.flow_config_path}...")

    flow_path = Path(settings.flow_config_path)

    if not flow_path.exists():
        error_msg = (
            f"Flow configuration file not found: {settings.flow_config_path}\n"
            f"Please ensure the flow configuration file exists."
        )
        logger.error(f"✗ {error_msg}")
        raise Exception(error_msg)

    if not flow_path.is_file():
        error_msg = (
            f"Flow configuration path is not a file: {settings.flow_config_path}"
        )
        logger.error(f"✗ {error_msg}")
        raise Exception(error_msg)

    try:
        with open(flow_path, "r", encoding="utf-8") as f:
            flow_data = json.load(f)

        logger.info(f"✓ Flow configuration file is valid")
        logger.info(f"  Loaded {len(flow_data)} flow entries")
        return True

    except json.JSONDecodeError as e:
        error_msg = f"Flow configuration file is not valid JSON: {str(e)}"
        logger.error(f"✗ {error_msg}")
        raise Exception(error_msg) from e

    except Exception as e:
        error_msg = f"Failed to read flow configuration: {str(e)}"
        logger.error(f"✗ {error_msg}")
        raise Exception(error_msg) from e


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.
    """
    logger.info("=" * 60)
    logger.info("Starting RAG Chatbot API...")
    logger.info("=" * 60)
    logger.info(f"Configuration:")
    logger.info(f"  Embedding Model: {settings.ollama_embedding_model}")
    logger.info(f"  LLM Model: {settings.ollama_llm_model}")
    logger.info(f"  Collection: {settings.qdrant_collection_name}")
    logger.info(f"  Flow Config: {settings.flow_config_path}")
    logger.info("=" * 60)

    try:
        logger.info("Running startup verification checks...")
        logger.info("")

        await verify_ollama_availability()
        logger.info("")

        await verify_qdrant_connection()
        logger.info("")

        verify_flow_config()
        logger.info("")

        logger.info("=" * 60)
        logger.info("✓ All startup checks passed successfully!")
        logger.info("✓ RAG Chatbot API is ready to accept requests")
        logger.info("=" * 60)

    except Exception as e:
        logger.error("=" * 60)
        logger.error("✗ STARTUP FAILED - Service dependencies not available")
        logger.error("=" * 60)
        logger.error(f"Error: {str(e)}")
        logger.error("=" * 60)
        logger.error("The application cannot start without required dependencies.")
        logger.error("Please fix the issues above and restart the application.")
        logger.error("=" * 60)

        sys.exit(1)

    yield

    logger.info("Shutting down RAG Chatbot API...")
    logger.info("Cleanup completed successfully")


app = FastAPI(
    title="Multilingual RAG Chatbot API",
    description="A chatbot API that combines semantic search with rule-based flow triggering",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint for health check."""
    return {
        "message": "Codeware - RAG Chatbot API",
        "status": "running",
        "version": "1.0.1",
    }


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
