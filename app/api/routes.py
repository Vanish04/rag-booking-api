from typing import Annotated

import httpx
from fastapi import APIRouter, Form, HTTPException, Request, UploadFile
from pypdf.errors import PdfReadError

from app.schemas import ChatRequest, ChatResponse, IngestResponse
from app.services.chunking import ChunkStrategy

router = APIRouter(prefix="/api/v1")


@router.post("/documents", response_model=IngestResponse, status_code=201)
async def upload(request: Request, file: UploadFile,
                 strategy: Annotated[ChunkStrategy, Form()] = ChunkStrategy.SENTENCE) -> IngestResponse:
    limit: int = request.app.state.settings.max_upload_bytes
    data = await file.read(limit + 1)
    if len(data) > limit:
        raise HTTPException(413, "File too large")
    try:
        return await request.app.state.ingestion.ingest(file.filename or "", data, strategy)
    except (ValueError, PdfReadError) as exc:
        raise HTTPException(422, str(exc)) from exc


@router.post("/chat", response_model=ChatResponse)
async def chat(request: Request, body: ChatRequest) -> ChatResponse:
    try:
        return await request.app.state.chat.reply(body.session_id, body.message)
    except httpx.HTTPError as exc:
        raise HTTPException(502, "LLM provider unavailable or rate limited") from exc
