# Delivery plan

## Phase 1 — Core foundation
- [x] Establish local API and configuration.
- [x] Add loopback-only Ollama adapter with no remote fallback.
- [x] Add deterministic intent labels.
- [x] Add responsive local chat interface.
- [x] Add API validation and automated tests.
- [x] Add Windows setup and launch scripts.
- [x] CI test suite passes on GitHub Actions.
- [ ] Verify runtime on the target Windows PC after Phases 1 and 2 are complete.

## Phase 2 — Private context
- [x] Opt-in local memory, disabled by default.
- [x] Manual save only; inspect, edit, individual delete, and delete-all controls.
- [x] Disable memory retrieval without silently deleting saved notes.
- [x] Credential-like memory content rejection.
- [x] Relevant memory retrieval sent only to loopback Ollama, clearly marked as untrusted reference data.
- [x] User-approved folder grants with explicit confirmation and revoke controls.
- [x] Read-only, on-demand File Hunter for supported text formats.
- [x] Skip hidden paths, symlinks, common system paths, and credential-like filenames.
- [x] Add tests for memory opt-in, retrieval, deletion, folder consent, file filtering, and local-only inference.
- [x] Add privacy and storage limitations to the UI and documentation.
- [ ] Verify runtime and Windows filesystem behavior on the target PC after implementation.

## Phase 3 — Hunters and research
- [ ] Web Hunter with citations and source-quality checks.
- [ ] Specialist task routing and bounded parallel work.
- [ ] Aggregation with disagreement and uncertainty reporting.

## Phase 4 — Voice
- [ ] Local speech-to-text option.
- [ ] Text-to-speech voice output.
- [ ] Push-to-talk and visible microphone state.

## Phase 5 — Desktop assistance
- [ ] Capability registry with least-privilege scopes.
- [ ] Preview and explicit confirmation for each consequential action.
- [ ] Audit log and cancellation/undo where possible.
- [ ] No unrestricted shell or autonomous destructive actions.
