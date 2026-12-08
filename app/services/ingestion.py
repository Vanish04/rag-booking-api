import asyncio
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from pypdf import PdfReader

from app.repositories.sql import Document, Sessions
from app.repositories.vectors import VectorStore
from app.schemas import IngestResponse
from app.services.chunking import ChunkStrategy, chunk_text
from app.services.embeddings import Embedder


def extract_text(filename: str, data: bytes) -> str:
    match Path(filename).suffix.lower():
        case ".txt":
            return data.decode("utf-8-sig")
        case ".pdf":
            return "\n".join(page.extract_text() or "" for page in PdfReader(BytesIO(data)).pages)
        case _:
            raise ValueError("Only .pdf and .txt files are supported")


class IngestionService:
    def __init__(self, embedder: Embedder, vectors: VectorStore, sessions: Sessions) -> None:
        self.embedder, self.vectors, self.sessions = embedder, vectors, sessions

    async def ingest(self, filename: str, data: bytes, strategy: ChunkStrategy) -> IngestResponse:
        chunks = chunk_text(await asyncio.to_thread(extract_text, filename, data), strategy)
        if not chunks:
            raise ValueError("No extractable text (scanned PDFs are not supported)")
        document_id = str(uuid4())
        await self.vectors.add(document_id, filename, chunks, await self.embedder.embed(chunks))
        try:
            async with self.sessions.begin() as session:
                session.add(Document(id=document_id, filename=filename, strategy=strategy, chunk_count=len(chunks)))
        except Exception:
            await self.vectors.delete(document_id)  # no orphan vectors
            raise
        return IngestResponse(document_id=document_id, filename=filename, strategy=strategy, chunk_count=len(chunks))
