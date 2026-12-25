from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from static_core.config import settings
from static_core.ollama_client import OllamaUnavailable, generate_reply
from static_core.planner import classify_intent
from static_core.schemas import ChatRequest, ChatResponse, HealthResponse

app = FastAPI(
    title="STATIC",
    description="Local-first, permissioned personal AI assistant",
    version="0.1.0",
)
app.mount("/assets", StaticFiles(directory="static"), name="assets")


@app.get("/", include_in_schema=False)
async def home():
    return FileResponse("static/index.html")


@app.get("/api/health", response_model=HealthResponse)
async def health():
    return HealthResponse(
        status="ok",
        app="STATIC",
        local_only=True,
        ollama_configured=bool(settings.ollama_url and settings.ollama_model),
    )


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    intent = classify_intent(request.message)
    try:
        answer = await generate_reply(request.message, intent)
    except OllamaUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return ChatResponse(
        answer=answer,
        intent=intent,
        model=settings.ollama_model,
        local_only=True,
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=settings.host, port=settings.port)
