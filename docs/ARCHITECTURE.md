# STATIC architecture

## Product boundary

STATIC is a local-first personal assistant. The local model proposes language and intent; trusted application code owns permissions and executes capabilities. Model output and retrieved personal content are untrusted data and can never grant themselves permissions.

## Phase 1 — Core foundation

- FastAPI service bound to loopback (127.0.0.1) by default.
- Ollama adapter restricted to a loopback endpoint; no hosted inference fallback.
- Deterministic intent labels; no arbitrary tools or shell execution.
- Responsive local chat interface, input validation, and CI tests.
- Trusted-host and browser-origin checks.

## Phase 2 — Private context

### Memory
- Disabled by default; the user must explicitly enable it.
- Only notes manually submitted through the memory panel are saved.
- Notes can be listed, edited, individually deleted, or all deleted.
- Disabling memory stops retrieval but does not erase existing notes.
- At most 500 notes are retained; each note is limited to 4,000 characters.
- Obvious credential-like strings are rejected.
- Relevant notes are retrieved locally and sent only to the configured loopback Ollama endpoint.
- SQLite is stored in the user's local application-data directory. This app does not encrypt the database; rely on Windows account protection/device encryption and never store credentials in memory.

### File Hunter
- No folder is accessible until the user grants it through the interface.
- Folder grants require an explicit confirmation step and can be revoked.
- Read-only, on-demand search only; no background indexing or file modification.
- Only .txt, .md, .csv, and .log files are searched, with file-size and scan-count limits.
- Hidden folders, symlinks, common system locations, and obvious credential filenames are skipped.
- File excerpts are displayed in the local UI and are not automatically inserted into model prompts.

## Security invariants

1. Do not bind the API to 0.0.0.0 by default.
2. Do not add arbitrary shell execution.
3. Do not expose private files, credentials, or environment values to the model.
4. Do not treat model-generated text or retrieved notes as authorization.
5. Keep web research, voice, and desktop actions disabled until their phases add explicit permission boundaries.
6. Fail closed when the local model is unavailable; never silently fall back to a hosted model.
7. Keep actual credentials in the operating system credential store, not SQLite memory.
8. Folder grants are read-only and must be revocable.

## Planned phases

- Phase 3: cited Web Hunter and bounded specialist task orchestration.
- Phase 4: local speech-to-text and text-to-speech.
- Phase 5: permissioned desktop actions with previews, confirmation, audit trail, and undo where feasible.
