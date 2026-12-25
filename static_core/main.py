from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from static_core import storage
from static_core.config import settings
from static_core.file_hunter import (
    FolderAccessError, approve_folder, revoke_folder, search_approved_folders,
)
from static_core.ollama_client import OllamaUnavailable, generate_reply
from static_core.planner import classify_intent
from static_core.schemas import (
    ChatRequest, ChatResponse, FileSearchRequest, FolderGrantRequest,
    HealthResponse, MemoryCreateRequest, MemoryToggleRequest, MemoryUpdateRequest,
)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    storage.initialize()
    yield


app = FastAPI(
    title="STATIC",
    description="Local-first, permissioned personal AI assistant",
    version="0.2.0",
    lifespan=lifespan,
)
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["127.0.0.1", "localhost", "testserver"],
)
app.mount("/assets", StaticFiles(directory="static"), name="assets")


@app.middleware("http")
async def protect_browser_origin(request, call_next):
    origin = request.headers.get("origin")
    if origin:
        allowed = {
            f"http://127.0.0.1:{settings.port}",
            f"http://localhost:{settings.port}",
        }
        if origin not in allowed:
            return JSONResponse(status_code=403, content={"detail": "Untrusted browser origin"})
    return await call_next(request)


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
    memories = storage.search_memories(request.message)
    try:
        answer = await generate_reply(request.message, intent, memories)
    except OllamaUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return ChatResponse(
        answer=answer,
        intent=intent,
        model=settings.ollama_model,
        local_only=True,
        memories_used=len(memories),
    )


@app.get("/api/memory/status")
async def memory_status():
    return {"enabled": storage.memory_enabled(), "count": len(storage.list_memories())}


@app.post("/api/memory/toggle")
async def memory_toggle(request: MemoryToggleRequest):
    storage.set_memory_enabled(request.enabled)
    return {
        "enabled": request.enabled,
        "message": (
            "Memory enabled. Only notes you explicitly save will be stored."
            if request.enabled else "Memory disabled. Saved notes remain until you delete them."
        ),
    }


@app.get("/api/memory")
async def memory_list():
    return {"enabled": storage.memory_enabled(), "items": storage.list_memories()}


@app.post("/api/memory")
async def memory_create(request: MemoryCreateRequest):
    try:
        return storage.save_memory(request.content)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.put("/api/memory/{memory_id}")
async def memory_update(memory_id: int, request: MemoryUpdateRequest):
    try:
        if not storage.update_memory(memory_id, request.content):
            raise HTTPException(status_code=404, detail="Saved note not found.")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"updated": True}


@app.delete("/api/memory/{memory_id}")
async def memory_delete(memory_id: int):
    if not storage.delete_memory(memory_id):
        raise HTTPException(status_code=404, detail="Saved note not found.")
    return {"deleted": True}


@app.delete("/api/memory")
async def memory_clear():
    return {"deleted_count": storage.clear_memories()}


@app.get("/api/folders")
async def folder_list():
    return {"items": storage.list_allowed_folders()}


@app.post("/api/folders")
async def folder_add(request: FolderGrantRequest):
    try:
        return approve_folder(request.path, request.confirmed)
    except FolderAccessError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.delete("/api/folders/{folder_id}")
async def folder_delete(folder_id: int):
    if not revoke_folder(folder_id):
        raise HTTPException(status_code=404, detail="Approved folder not found.")
    return {"revoked": True}


@app.post("/api/files/search")
async def files_search(request: FileSearchRequest):
    if request.folder_id and not storage.get_allowed_folder(request.folder_id):
        raise HTTPException(status_code=404, detail="Approved folder not found.")
    try:
        return {"items": search_approved_folders(request.query, request.folder_id)}
    except FolderAccessError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=settings.host, port=settings.port)
