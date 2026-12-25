from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)


class ChatResponse(BaseModel):
    answer: str
    intent: str
    model: str
    local_only: bool = True
    memories_used: int = 0


class HealthResponse(BaseModel):
    status: str
    app: str
    local_only: bool
    ollama_configured: bool


class MemoryToggleRequest(BaseModel):
    enabled: bool


class MemoryCreateRequest(BaseModel):
    content: str = Field(min_length=1, max_length=4000)


class FolderGrantRequest(BaseModel):
    path: str = Field(min_length=1, max_length=1000)
    confirmed: bool = False


class FileSearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=200)
    folder_id: int | None = Field(default=None, ge=1)


class MemoryUpdateRequest(BaseModel):
    content: str = Field(min_length=1, max_length=4000)
