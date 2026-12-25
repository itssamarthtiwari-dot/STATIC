# STATIC — Ethical, local-first JARVIS

STATIC is a personal AI assistant designed around privacy, transparency, and user control.

**Core principle:** the model can suggest; trusted application code decides what is allowed. Model output never grants itself permissions.

## Phase 1 status

The first foundation includes:
- A FastAPI service that binds to 127.0.0.1 by default.
- A local Ollama adapter with no hosted-model fallback.
- A deterministic intent planner that labels requests but does not execute them.
- A lightweight local chat interface.
- Input validation and initial automated tests.
- Windows setup and launch scripts.

Not enabled yet: private file access, persistent memory, web research, voice, and desktop control.

## Windows 11 setup

Requirements: Python 3.11+ and Ollama.

1. Install Python from https://www.python.org/downloads/windows/ and Ollama from https://ollama.com/download.
2. Open PowerShell in this repository.
3. Run:
   ```powershell
   .\scripts\setup-windows.ps1
   ```
4. In Ollama, pull the configured model (default: qwen2.5:7b):
   ```powershell
   ollama pull qwen2.5:7b
   ```
5. Start STATIC:
   ```powershell
   .\scripts\start-windows.ps1
   ```
6. Open http://127.0.0.1:8765.

The model is configurable in the local .env file. Choose a model that fits your machine and verify performance locally.

## Security commitments

- Local API binding by default; do not expose it to the network.
- No arbitrary shell execution.
- No hidden access to files or credentials.
- No secrets in model prompts or ordinary memory.
- No remote inference fallback.
- Future capabilities require explicit scopes and user approval.

## Roadmap

1. Core foundation — local API, model adapter, planner, UI, tests.
2. Private context — opt-in memory and an allowlisted, read-only File Hunter.
3. Hunters — cited web research, specialist routing, and evidence-aware aggregation.
4. Voice — speech recognition and spoken responses.
5. Desktop assistance — permissioned actions, previews, confirmations, audit trail, and undo where feasible.

See [the architecture](docs/ARCHITECTURE.md) and [phase checklist](docs/PHASES.md).
