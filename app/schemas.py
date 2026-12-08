from pydantic import BaseModel, Field


class IngestResponse(BaseModel):
    document_id: str
    filename: str
    strategy: str
    chunk_count: int


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=8, max_length=64)
    message: str = Field(min_length=1, max_length=2000)


class Source(BaseModel):
    filename: str
    text: str
    score: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source] = []
    booking_id: int | None = None
