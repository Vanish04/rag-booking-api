from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from qdrant_client import AsyncQdrantClient
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.api.routes import router
from app.config import Settings
from app.repositories.memory import ChatMemory
from app.repositories.sql import Base
from app.repositories.vectors import VectorStore
from app.services.chat import ChatService
from app.services.embeddings import Embedder
from app.services.ingestion import IngestionService
from app.services.llm import LLMClient


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = Settings()
    engine = create_async_engine(settings.database_url)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    qdrant = AsyncQdrantClient(url=settings.qdrant_url)
    vectors = VectorStore(qdrant)
    await vectors.ensure_collection(settings.embedding_dim)
    redis = Redis.from_url(settings.redis_url, decode_responses=True)
    http = httpx.AsyncClient(base_url=settings.llm_base_url, timeout=30,
                             headers={"Authorization": f"Bearer {settings.llm_api_key}"})
    embedder = Embedder(settings.embedding_model)
    app.state.settings = settings
    app.state.ingestion = IngestionService(embedder, vectors, sessions)
    app.state.chat = ChatService(LLMClient(http, settings.llm_model), embedder, vectors,
                                 ChatMemory(redis), sessions, settings)
    yield
    await http.aclose()
    await redis.aclose()
    await qdrant.close()
    await engine.dispose()


app = FastAPI(title="Document RAG and Interview Booking", lifespan=lifespan)
app.include_router(router)
