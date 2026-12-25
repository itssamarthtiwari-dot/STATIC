from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)


class ChatResponse(BaseModel):
    answer: str
    intent: str
    model: str
    local_only: bool = True


class HealthResponse(BaseModel):
    status: str
    app: str
    local_only: bool
    ollama_configured: bool
