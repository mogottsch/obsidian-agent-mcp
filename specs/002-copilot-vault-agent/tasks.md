---

description: "Task list for Copilot Vault Agent"
---

# Tasks: Copilot Vault Agent

**Input**: Design documents from `/specs/002-copilot-vault-agent/`
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md`

**Tests**: Contract, integration, and unit tests are required for each user story and for Copilot,
MCP, persistence, and vault-safety boundaries.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`, `US3`)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Establish the Python project, dependency workflow, and runtime configuration for the Copilot-backed service.

- [x] T001 Initialize package metadata, runtime dependencies, and tool commands in `pyproject.toml`
- [x] T002 Create environment defaults for vault path, data path, and Copilot runtime configuration in `.env.example`
- [x] T003 [P] Configure Ruff, pytest, coverage, and strict typing in `pyproject.toml`
- [x] T004 [P] Create package bootstrap and module layout markers in `src/obsidian_mcp/__init__.py`
- [x] T005 [P] Update ignore patterns for Python caches, local vault data, and environment files in `.gitignore`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Build the typed storage, vault policy, snapshot diffing, and Copilot orchestration primitives required by all stories.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [x] T006 Create typed runtime settings and Copilot backend configuration in `src/obsidian_mcp/config.py`
- [x] T007 [P] Create request, response, and contract Pydantic models in `src/obsidian_mcp/models/api.py`
- [x] T008 [P] Create domain, run-journal, and vault action models in `src/obsidian_mcp/models/domain.py`
- [x] T009 [P] Create persistence row models and typed error payloads in `src/obsidian_mcp/models/persistence.py` and `src/obsidian_mcp/models/errors.py`
- [x] T010 Create SQLite schema and async database bootstrap for sessions, messages, runs, and action journals in `src/obsidian_mcp/storage/db.py`
- [x] T011 [P] Create session and message repository scaffolding in `src/obsidian_mcp/repositories/session_repository.py` and `src/obsidian_mcp/repositories/message_repository.py`
- [x] T012 [P] Create run journal repository for per-request action tracking in `src/obsidian_mcp/repositories/run_repository.py`
- [x] T013 [P] Implement vault path validation and protected-path policy in `src/obsidian_mcp/vault/policy.py`
- [x] T014 [P] Implement atomic note create, update, and delete helpers in `src/obsidian_mcp/vault/writer.py`
- [x] T015 Create per-run permitted-file snapshot and diff helpers inside `src/obsidian_mcp/services/message_service.py`
- [x] T016 Create Copilot client lifecycle, strict typed session orchestration, and permission controls in `src/obsidian_mcp/services/copilot_service.py`
- [x] T017 Create strictly typed public MCP server bootstrap and shared application context wiring in `src/obsidian_mcp/mcp_server.py`
- [x] T018 Create application entrypoint and service startup lifecycle in `src/obsidian_mcp/app.py`

**Checkpoint**: Core infrastructure is ready, and user story implementation can begin.

---

## Phase 3: User Story 1 - Run Copilot Against a Vault (Priority: P1) 🎯 MVP

**Goal**: Let a client send a message that is executed by the real Copilot-backed workflow against one configured vault, with actual change reporting from tool execution.

**Independent Test**: Start the service with a configured vault, send a new-session message, and confirm the response contains a reply plus a change summary that matches actual vault mutations.

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T020 [P] [US1] Add `send_message` success and empty-change response coverage in `tests/unit/test_mcp_server.py` and `tests/integration/test_send_message_flow.py`
- [x] T021 [P] [US1] Add integration coverage for Copilot-backed vault mutation reporting and no-op runs in `tests/integration/test_send_message_flow.py`
- [x] T022 [P] [US1] Add unit coverage for permitted-file snapshot filtering and change summary derivation in `tests/unit/test_message_service.py`

### Implementation for User Story 1

- [x] T023 [P] [US1] Implement session creation persistence with Copilot backend session identifiers in `src/obsidian_mcp/repositories/session_repository.py`
- [x] T024 [P] [US1] Implement run creation and latest-run summary persistence in `src/obsidian_mcp/repositories/run_repository.py`
- [x] T025 [US1] Implement new-session Copilot execution workflow and backend failure mapping in `src/obsidian_mcp/services/copilot_service.py`
- [x] T026 [US1] Implement `send_message` orchestration that creates runs, invokes Copilot, and returns actual change summaries in `src/obsidian_mcp/services/message_service.py`
- [x] T027 [US1] Implement public `send_message` MCP handling in `src/obsidian_mcp/mcp_server.py`

**Checkpoint**: User Story 1 should be independently functional and demonstrate the intended Copilot-vault-agent behavior.

---

## Phase 4: User Story 2 - Continue a Stateful Copilot Session (Priority: P2)

**Goal**: Let clients resume persisted Copilot-backed sessions and list them in most-recent-first order.

**Independent Test**: Create a session, continue it with a second request, then confirm `list_sessions` shows the updated session first and the backend session context is reused.

### Tests for User Story 2

- [x] T028 [P] [US2] Add `list_sessions` ordering and preview coverage in `tests/unit/test_mcp_server.py` and `tests/integration/test_send_message_flow.py`
- [ ] T029 [P] [US2] Add integration coverage for resumed Copilot-backed session flow in `tests/integration/test_session_continuation.py`
- [x] T030 [P] [US2] Add unit coverage for preview generation and session ordering in `tests/unit/test_session_service.py`

### Implementation for User Story 2

- [x] T031 [US2] Implement session listing and resumed-session lookup queries in `src/obsidian_mcp/repositories/session_repository.py`
- [x] T032 [US2] Implement resumed Copilot session handling and preview updates in `src/obsidian_mcp/services/copilot_service.py` and `src/obsidian_mcp/services/session_service.py`
- [x] T033 [US2] Implement public `list_sessions` MCP handling in `src/obsidian_mcp/mcp_server.py`

**Checkpoint**: User Stories 1 and 2 should both work independently with persisted session continuity.

---

## Phase 5: User Story 3 - Inspect Recent Session Context (Priority: P3)

**Goal**: Return one session with recent messages and the latest run-scoped change summary so clients can inspect what Copilot just did.

**Independent Test**: Request a known session and confirm the response includes session metadata, a capped recent-message window, and the latest change summary from the most recent run only.

### Tests for User Story 3

- [x] T034 [P] [US3] Add `get_session` payload-shape coverage in `tests/unit/test_mcp_server.py`
- [x] T035 [P] [US3] Add integration coverage for recent-message windowing and latest-run summary behavior in `tests/integration/test_send_message_flow.py`
- [x] T036 [P] [US3] Add unit coverage for session detail assembly from messages and run journals in `tests/unit/test_session_service.py` and `tests/unit/test_repositories.py`

### Implementation for User Story 3

- [x] T037 [US3] Implement recent-message and latest-run summary queries in `src/obsidian_mcp/repositories/message_repository.py` and `src/obsidian_mcp/repositories/run_repository.py`
- [x] T038 [US3] Implement session detail assembly and window enforcement in `src/obsidian_mcp/services/session_service.py`
- [x] T039 [US3] Implement public `get_session` MCP handling in `src/obsidian_mcp/mcp_server.py`

**Checkpoint**: All user stories should now be independently functional and externally testable.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Finalize observability, security controls, documentation, and repository-wide validation.

- [x] T040 [P] Add structured logging for Copilot session startup, persistence, snapshot diffing, vault reads, and retryable conflicts in `src/obsidian_mcp/app.py`, `src/obsidian_mcp/services/copilot_service.py`, and `src/obsidian_mcp/services/message_service.py`
- [ ] T041 [P] Add integration coverage for protected-path denial and retryable same-session conflicts in `tests/integration/test_vault_safety.py`
- [ ] T042 [P] Add integration coverage for authenticated Copilot readiness checks and backend-unavailable failures in `tests/integration/test_copilot_backend_failures.py`
- [x] T043 [P] Align contributor and verification documentation with the corrected Copilot-backed architecture in `specs/002-copilot-vault-agent/quickstart.md` and `AGENTS.md`
- [ ] T044 Run `uv sync`, `uv run ruff check`, `uv run ruff format --check`, and `uv run pytest --cov=src --cov-report=term-missing --cov-fail-under=90` from `pyproject.toml`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies, can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion and blocks all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational completion and defines the MVP
- **User Story 2 (Phase 4)**: Depends on User Story 1 session creation and Copilot orchestration
- **User Story 3 (Phase 5)**: Depends on User Story 1 run journaling and benefits from User Story 2 session reuse
- **Polish (Phase 6)**: Depends on all targeted user stories being complete

### User Story Dependencies

- **US1**: No dependency on other user stories after Foundational
- **US2**: Depends on US1 session creation, persistence, and Copilot execution
- **US3**: Depends on US1 run journals and stored messages

### Within Each User Story

- Tests MUST be written and fail before implementation
- Repository and model work precedes service orchestration
- Services precede MCP handlers
- Story-specific behavior must be complete before moving to the next priority

### Parallel Opportunities

- `T003`, `T004`, and `T005` can run in parallel after `T001` and `T002`
- `T007` to `T014` can run in parallel once `T006` establishes shared configuration constraints
- All test tasks marked `[P]` within a story can run in parallel
- `T023` and `T024` can run in parallel before `T025` and `T026`
- Polish tasks `T040` to `T043` can run in parallel before final validation `T044`

---

## Parallel Example: User Story 1

```bash
# Launch all User Story 1 tests together:
Task: "T020 Add contract coverage for send_message success and empty-change responses in tests/contract/test_send_message.py"
Task: "T021 Add integration coverage for Copilot-backed vault mutation reporting in tests/integration/test_send_message_flow.py"
Task: "T022 Add unit coverage for snapshot filtering and change summary derivation in tests/unit/test_message_service.py"

# Launch independent persistence work after tests fail:
Task: "T023 Implement session creation persistence with Copilot backend session identifiers in src/obsidian_mcp/repositories/session_repository.py"
Task: "T024 Implement run creation and latest-run summary persistence in src/obsidian_mcp/repositories/run_repository.py"
```

## Parallel Example: User Story 2

```bash
# Launch all User Story 2 tests together:
Task: "T028 Add contract coverage for list_sessions ordering and preview fields in tests/contract/test_list_sessions.py"
Task: "T029 Add integration coverage for resumed Copilot-backed session flow in tests/integration/test_session_continuation.py"
Task: "T030 Add unit coverage for preview generation and session ordering in tests/unit/test_session_service.py"
```

## Parallel Example: User Story 3

```bash
# Launch all User Story 3 tests together:
Task: "T034 Add contract coverage for get_session payload shape in tests/contract/test_get_session.py"
Task: "T035 Add integration coverage for recent-message windowing and latest-run summary behavior in tests/integration/test_get_session.py"
Task: "T036 Add unit coverage for session detail assembly from messages and run journals in tests/unit/test_get_session.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. Validate the Copilot-backed vault workflow independently with contract, unit, and integration tests
5. Demo or verify that actual vault mutations are reported from tool execution

### Incremental Delivery

1. Deliver the real Copilot-backed vault execution path in US1
2. Add persisted session continuation and listing in US2
3. Add session inspection with latest-run history in US3
4. Finish with observability, failure handling, and full validation in Phase 6

### Parallel Team Strategy

1. One developer can own Copilot permission and snapshot-diff behavior while another builds persistence and session models
2. After Phase 2, US1 remains the first priority and should finish before other stories branch off
3. Once US1 is stable, US2 and US3 can proceed in parallel with coordination around shared session repositories and services

---

## Notes

- Every task includes an exact file path and follows the required checklist format
- Total tasks: 44
- User story tasks are independently testable and ordered by business priority
- MVP scope is Phase 3, User Story 1 only
- Final validation is centralized in `T044`
