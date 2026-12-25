# Delivery plan

## Phase 1 — Core foundation
- [x] Establish local API and configuration.
- [x] Add local Ollama adapter with no remote fallback.
- [x] Add deterministic intent labels.
- [x] Add minimal local chat interface.
- [x] Add initial tests.
- [ ] Run tests and lint in a Windows/Python environment.
- [ ] Verify Ollama model setup on the target machine.

## Phase 2 — Private context
- [ ] Opt-in local memory with inspect, edit, and delete controls.
- [ ] Read-only File Hunter restricted to user-approved folders.
- [ ] Never index credential stores or hidden/system folders by default.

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
