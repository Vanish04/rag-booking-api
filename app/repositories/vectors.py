from uuid import uuid4

from qdrant_client import AsyncQdrantClient, models

from app.schemas import Source

COLLECTION = "chunks"


class VectorStore:
    def __init__(self, client: AsyncQdrantClient) -> None:
        self.client = client

    async def ensure_collection(self, dim: int) -> None:
        if not await self.client.collection_exists(COLLECTION):
            params = models.VectorParams(size=dim, distance=models.Distance.COSINE)
            await self.client.create_collection(COLLECTION, vectors_config=params)

    async def add(self, document_id: str, filename: str, chunks: list[str], vectors: list[list[float]]) -> None:
        points = [
            models.PointStruct(id=str(uuid4()), vector=v, payload={"document_id": document_id, "filename": filename, "text": c})
            for c, v in zip(chunks, vectors, strict=True)
        ]
        await self.client.upsert(COLLECTION, points=points)

    async def delete(self, document_id: str) -> None:
        match = models.FieldCondition(key="document_id", match=models.MatchValue(value=document_id))
        await self.client.delete(COLLECTION, points_selector=models.Filter(must=[match]))

    async def search(self, vector: list[float], min_score: float, limit: int = 4) -> list[Source]:
        result = await self.client.query_points(COLLECTION, query=vector, limit=limit, score_threshold=min_score)
        return [Source(filename=p.payload["filename"], text=p.payload["text"], score=p.score) for p in result.points if p.payload]
