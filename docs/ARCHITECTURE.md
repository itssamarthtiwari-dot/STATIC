# STATIC architecture

## Product boundary

STATIC is a local-first personal assistant. The local model proposes language and intent; trusted application code owns permissions and executes capabilities. Model output is untrusted data and can never grant itself access.

## Phase 1

- FastAPI service bound to loopback (127.0.0.1) by default.
- Ollama adapter sends prompts only to the configured local Ollama endpoint.
- Deterministic intent labels; no tools are registered or executable.
- Minimal browser interface.
- Health endpoint and input validation.
- Automated tests for intent classification and API validation.

## Security invariants

1. Do not bind the API to 0.0.0.0 by default.
2. Do not add arbitrary shell execution.
3. Do not expose private files, credentials, or environment values to the model.
4. Do not treat model-generated text as authorization.
5. Keep memory, web research, file access, and desktop actions disabled until their phases add explicit permission boundaries.
6. Fail closed when the local model is unavailable; never silently fall back to a hosted model.
7. Keep secrets in the operating system credential store when credentials are introduced.

## Planned phases

- Phase 2: opt-in local memory and a read-only, allowlisted File Hunter.
- Phase 3: cited Web Hunter and bounded specialist task orchestration.
- Phase 4: speech-to-text and text-to-speech.
- Phase 5: permissioned desktop actions with previews, confirmation, audit trail, and undo where feasible.
