# STATIC — Ethical, local-first JARVIS

STATIC is a personal AI assistant designed around privacy, transparency, and user control.

**Core principle:** the model can suggest; trusted application code decides what is allowed. Model output never grants itself permissions.

## Implemented foundations

### Phase 1 — Core
- FastAPI service bound to 127.0.0.1 by default.
- Local Ollama adapter restricted to loopback; no hosted-model fallback.
- Deterministic intent planner, responsive chat interface, input validation, and automated tests.
- Windows setup and launch scripts.

### Phase 2 — Private context
- Memory is disabled by default and requires an explicit opt-in.
- Only manually saved notes are stored; users can inspect, edit, and delete notes.
- Disabling memory stops retrieval; saved notes remain until deleted.
- Obvious credential-like content is rejected.
- Read-only File Hunter searches only folders the user explicitly approves and can revoke.
- File search is on demand, limited to plain-text formats, and skips hidden paths, symlinks, system locations, and obvious credential filenames.

## Privacy notes

- The database is stored in the user's local application-data directory.
- This app does **not** encrypt its SQLite database. Use Windows account protection and device encryption; never store passwords, recovery codes, private keys, or API tokens in memory.
- Relevant saved notes are sent only to the configured local Ollama endpoint, which is validated as loopback-only.
- File search excerpts are shown in the local interface and are not automatically sent to the model.
- The API must remain on 127.0.0.1. Do not expose it to your network.

## Windows 11 setup

We will do the PC installation only after Phases 1 and 2 are complete. When ready, requirements are Python 3.11+ and Ollama.

1. Install Python from https://www.python.org/downloads/windows/ and Ollama from https://ollama.com/download.
2. Open PowerShell in this repository.
3. Run:
   ```powershell
   .\scripts\setup-windows.ps1
   ```
4. Pull the configured model (default: qwen2.5:7b):
   ```powershell
   ollama pull qwen2.5:7b
   ```
5. Start STATIC:
   ```powershell
   .\scripts\start-windows.ps1
   ```
6. Open http://127.0.0.1:8765.

The model is configurable in the local .env file. We will benchmark model choices on your PC before settling on a final one.

## Roadmap

1. Core foundation — implemented; CI tests passing.
2. Private context — implemented; automated tests being run in CI.
3. Hunters — cited web research, specialist routing, and evidence-aware aggregation.
4. Voice — speech recognition and spoken responses.
5. Desktop assistance — permissioned actions, previews, confirmations, audit trail, and undo where feasible.

See [the architecture](docs/ARCHITECTURE.md) and [phase checklist](docs/PHASES.md).
