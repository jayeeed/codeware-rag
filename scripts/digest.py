"""
PDF Digest Script for Qdrant Vector Database

Usage:
    python digest.py
"""

import asyncio
import logging
import sys
import os
from pathlib import Path
from typing import List, Dict, Any
import uuid

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config import settings
from services.embedding_service import EmbeddingService
from services.vector_store_service import VectorStoreService

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

PDF_FILE_PATH = "./data/resume.pdf"
CHUNK_SIZE = 700
CHUNK_OVERLAP = 120


class PDFProcessor:
    """Handles PDF text extraction and processing."""

    def __init__(self):
        """Initialize PDF processor with required dependencies."""
        try:
            import PyPDF2

            self.PyPDF2 = PyPDF2
        except ImportError:
            logger.error("PyPDF2 not found. Install with: pip install PyPDF2")
            raise ImportError("PyPDF2 is required for PDF processing")

    def extract_text(self, pdf_path: str) -> str:
        """
        Extract text from PDF file.
        """
        try:
            with open(pdf_path, "rb") as file:
                pdf_reader = self.PyPDF2.PdfReader(file)
                text = ""

                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        page_text = page.extract_text()
                        if page_text:
                            text += f"\n--- Page {page_num + 1} ---\n{page_text}"
                    except Exception as e:
                        logger.warning(
                            f"Failed to extract text from page {page_num + 1}: {e}"
                        )
                        continue

                if not text.strip():
                    raise Exception("No text could be extracted from the PDF")

                logger.info(
                    f"Extracted {len(text)} characters from {len(pdf_reader.pages)} pages"
                )
                return text.strip()

        except Exception as e:
            logger.error(f"Failed to extract text from PDF: {e}")
            raise


class TextChunker:
    """Handles text chunking for optimal embedding."""

    def __init__(self, chunk_size: int = 800, chunk_overlap: int = 150):
        """
        Initialize text chunker.
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_text(self, text: str, source: str) -> List[Dict[str, Any]]:
        """
        Split text into overlapping chunks.
        """
        if not text or not text.strip():
            return []

        chunks = []
        text = text.strip()

        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]

        current_chunk = ""
        chunk_index = 0

        for paragraph in paragraphs:
            if len(current_chunk) + len(paragraph) + 2 > self.chunk_size:
                if current_chunk:
                    # Save current chunk
                    chunks.append(
                        {
                            "text": current_chunk.strip(),
                            "source": source,
                            "chunk_index": chunk_index,
                            "metadata": {
                                "chunk_size": len(current_chunk),
                                "total_chunks": 0,
                            },
                        }
                    )
                    chunk_index += 1

                    if self.chunk_overlap > 0:
                        overlap_text = current_chunk[-self.chunk_overlap :]
                        current_chunk = overlap_text + "\n\n" + paragraph
                    else:
                        current_chunk = paragraph
                else:
                    if len(paragraph) > self.chunk_size:
                        words = paragraph.split()
                        temp_chunk = ""

                        for word in words:
                            if len(temp_chunk) + len(word) + 1 > self.chunk_size:
                                if temp_chunk:
                                    chunks.append(
                                        {
                                            "text": temp_chunk.strip(),
                                            "source": source,
                                            "chunk_index": chunk_index,
                                            "metadata": {
                                                "chunk_size": len(temp_chunk),
                                                "total_chunks": 0,
                                            },
                                        }
                                    )
                                    chunk_index += 1

                                    if self.chunk_overlap > 0:
                                        overlap_words = temp_chunk.split()[-10:]
                                        temp_chunk = (
                                            " ".join(overlap_words) + " " + word
                                        )
                                    else:
                                        temp_chunk = word
                                else:
                                    temp_chunk = word
                            else:
                                temp_chunk += " " + word if temp_chunk else word

                        current_chunk = temp_chunk
                    else:
                        current_chunk = paragraph
            else:
                current_chunk += "\n\n" + paragraph if current_chunk else paragraph

        if current_chunk.strip():
            chunks.append(
                {
                    "text": current_chunk.strip(),
                    "source": source,
                    "chunk_index": chunk_index,
                    "metadata": {"chunk_size": len(current_chunk), "total_chunks": 0},
                }
            )

        total_chunks = len(chunks)
        for chunk in chunks:
            chunk["metadata"]["total_chunks"] = total_chunks

        logger.info(
            f"Created {total_chunks} chunks from text (avg size: {sum(len(c['text']) for c in chunks) // total_chunks if chunks else 0} chars)"
        )
        return chunks


class PDFDigester:
    """Main class for processing PDFs and storing in Qdrant."""

    def __init__(self):
        """Initialize PDF digester with services."""
        self.embedding_service = EmbeddingService(
            ollama_url=settings.ollama_host, model_name=settings.ollama_embedding_model
        )

        self.vector_store = VectorStoreService(
            host_url=settings.qdrant_host,
            api_key=settings.qdrant_api_key,
            collection_name=settings.qdrant_collection_name,
            vector_size=settings.qdrant_vector_size,
        )

        self.pdf_processor = PDFProcessor()

    async def digest_pdf(
        self, pdf_path: str, chunk_size: int = 1000, chunk_overlap: int = 200
    ) -> None:
        """
        Process PDF and store embeddings in Qdrant.
        """
        try:
            if not os.path.exists(pdf_path):
                raise FileNotFoundError(f"PDF file not found: {pdf_path}")

            if not pdf_path.lower().endswith(".pdf"):
                raise ValueError("File must be a PDF")

            logger.info(f"Starting PDF digest process for: {pdf_path}")

            await self.vector_store.initialize()

            logger.info("Extracting text from PDF...")
            text = self.pdf_processor.extract_text(pdf_path)

            logger.info("Chunking text...")
            chunker = TextChunker(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
            chunks = chunker.chunk_text(text, source=os.path.basename(pdf_path))

            if not chunks:
                raise Exception("No chunks created from PDF text")

            logger.info(f"Generating embeddings for {len(chunks)} chunks...")

            points = []
            for i, chunk in enumerate(chunks):
                try:
                    embedding = await self.embedding_service.embed_text(chunk["text"])

                    point = {
                        "id": str(uuid.uuid4()),
                        "vector": embedding,
                        "payload": {
                            "text": chunk["text"],
                            "source": chunk["source"],
                            "chunk_index": chunk["chunk_index"],
                            "chunk_size": chunk["metadata"]["chunk_size"],
                            "total_chunks": chunk["metadata"]["total_chunks"],
                            "pdf_path": pdf_path,
                        },
                    }
                    points.append(point)

                    if (i + 1) % 10 == 0:
                        logger.info(f"Processed {i + 1}/{len(chunks)} chunks")

                except Exception as e:
                    logger.error(f"Failed to process chunk {i}: {e}")
                    continue

            if not points:
                raise Exception("No embeddings generated successfully")

            logger.info(f"Storing {len(points)} embeddings in Qdrant...")
            await self._store_points(points)

            logger.info(f"✅ Successfully processed PDF: {pdf_path}")
            logger.info(f"   - Extracted text: {len(text):,} characters")
            logger.info(f"   - Created chunks: {len(chunks)}")
            logger.info(f"   - Stored embeddings: {len(points)}")

        except Exception as e:
            logger.error(f"❌ Failed to digest PDF: {e}")
            raise

    async def _store_points(self, points: List[Dict[str, Any]]) -> None:
        try:
            from qdrant_client.models import PointStruct

            qdrant_points = [
                PointStruct(
                    id=point["id"], vector=point["vector"], payload=point["payload"]
                )
                for point in points
            ]

            batch_size = 100
            for i in range(0, len(qdrant_points), batch_size):
                batch = qdrant_points[i : i + batch_size]
                await self.vector_store.client.upsert(
                    collection_name=self.vector_store.collection_name, points=batch
                )
                logger.info(
                    f"Stored batch {i // batch_size + 1}/{(len(qdrant_points) + batch_size - 1) // batch_size}"
                )

        except Exception as e:
            logger.error(f"Failed to store points in Qdrant: {e}")
            raise


async def main():
    """Main function to run the PDF digest script."""
    try:
        digester = PDFDigester()
        await digester.digest_pdf(
            pdf_path=PDF_FILE_PATH,
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
        )

    except KeyboardInterrupt:
        logger.info("Process interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Script failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
