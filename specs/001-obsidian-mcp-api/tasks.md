---

description: "Task list for Obsidian MCP Session API"
---

# Tasks: Obsidian MCP Session API

**Input**: Design documents from `/specs/001-obsidian-mcp-api/`
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md`

**Tests**: Contract, integration, and unit tests are required for every user story and changed boundary.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`, `US3`)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initialize the Python project, dependency management, and repository-wide quality tooling.

- [X] T001 Initialize project metadata, dependencies, and tool entry points in `pyproject.toml`
- [X] T002 Create the package bootstrap in `src/obsidian_mcp/__init__.py`
- [X] T003 [P] Configure Ruff, pytest, coverage, and pyright defaults in `pyproject.toml`
- [X] T004 [P] Add local runtime defaults and ignored secrets guidance in `.env.example`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Build the typed infrastructure and safety mechanisms required before any user story work.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [X] T005 Create typed runtime settings and constants in `src/obsidian_mcp/config.py`
- [X] T006 [P] Create request and response Pydantic models in `src/obsidian_mcp/models/api.py`
- [X] T007 [P] Create domain and persistence Pydantic models in `src/obsidian_mcp/models/domain.py`
- [X] T008 [P] Create typed error models and error mapping helpers in `src/obsidian_mcp/models/errors.py`
- [X] T009 Create SQLite engine, sessions, and schema bootstrap in `src/obsidian_mcp/storage/db.py`
- [X] T010 [P] Create session repository scaffolding in `src/obsidian_mcp/repositories/session_repository.py`
- [X] T011 [P] Create message repository scaffolding in `src/obsidian_mcp/repositories/message_repository.py`
- [X] T012 [P] Implement vault path validation and protected-path rules in `src/obsidian_mcp/vault/policy.py`
- [X] T013 [P] Implement atomic create, update, and delete helpers in `src/obsidian_mcp/vault/writer.py`
- [X] T014 [P] Create typed agent service contract and adapter boundary in `src/obsidian_mcp/services/agent_service.py`
- [X] T015 Create vault service orchestration and write-outcome logging over policy and writer helpers in `src/obsidian_mcp/services/vault_service.py`
- [X] T016 Create MCP server bootstrap and shared handler registration in `src/obsidian_mcp/mcp_server.py`
- [X] T017 Create application entrypoint and lifecycle wiring in `src/obsidian_mcp/app.py`

**Checkpoint**: Foundation ready, user story implementation can now begin in parallel.

---

## Phase 3: User Story 1 - Start an Editing Session (Priority: P1) 🎯 MVP

**Goal**: Allow a client to create a new session, send a first message, apply safe note changes, and receive a reply with the latest change summary.

**Independent Test**: Send a valid `send_message` request without a session identifier and confirm a new session is created, a reply is returned, and the change summary is always present.

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T018 [P] [US1] Add contract coverage for `send_message` creation and retryable conflict responses in `tests/contract/test_send_message.py`
- [X] T019 [P] [US1] Add integration coverage for new-session creation, empty change summaries, and overlapping write rejection in `tests/integration/test_send_message_create_session.py`
- [X] T020 [P] [US1] Add unit coverage for title rules, validation, default change summaries, and protected-path rejection in `tests/unit/test_send_message_create.py`

### Implementation for User Story 1

- [X] T021 [P] [US1] Implement session creation persistence, timestamps, and structured repository logging in `src/obsidian_mcp/repositories/session_repository.py`
- [X] T022 [P] [US1] Implement message append, latest change summary persistence, and repository logging in `src/obsidian_mcp/repositories/message_repository.py`
- [X] T023 [US1] Implement session creation workflow and preview generation in `src/obsidian_mcp/services/session_service.py`
- [X] T024 [US1] Implement `send_message` orchestration, conflict rejection, change tracking, and agent-call logging in `src/obsidian_mcp/services/message_service.py`
- [X] T025 [US1] Implement the `send_message` MCP tool handler in `src/obsidian_mcp/mcp_server.py`

**Checkpoint**: User Story 1 should be fully functional and testable independently.

---

## Phase 4: User Story 2 - Resume and Review Sessions (Priority: P2)

**Goal**: Let clients list resumable sessions and continue an existing session with correct ordering and preview updates.

**Independent Test**: Create a session, continue it, then request the session list and confirm ordering, preview text, and continuation behavior are correct.

### Tests for User Story 2

- [X] T026 [P] [US2] Add contract coverage for `list_sessions` summaries in `tests/contract/test_list_sessions.py`
- [X] T027 [P] [US2] Add integration coverage for continuation and preview ordering in `tests/integration/test_session_continuation.py`
- [X] T028 [P] [US2] Add unit coverage for session ordering and preview updates in `tests/unit/test_list_sessions.py`

### Implementation for User Story 2

- [X] T029 [US2] Implement session listing and ordering queries in `src/obsidian_mcp/repositories/session_repository.py`
- [X] T030 [US2] Implement continuation metadata updates and summary reads in `src/obsidian_mcp/services/session_service.py`
- [X] T031 [US2] Implement the `list_sessions` MCP tool handler in `src/obsidian_mcp/mcp_server.py`

**Checkpoint**: User Stories 1 and 2 should both work independently.

---

## Phase 5: User Story 3 - Inspect Recent Session Context (Priority: P3)

**Goal**: Return one session with recent messages and the latest change summary for context-aware continuation.

**Independent Test**: Request a known session and confirm the response includes metadata, a capped recent-message window, and the latest change summary only.

### Tests for User Story 3

- [X] T032 [P] [US3] Add contract coverage for `get_session` in `tests/contract/test_get_session.py`
- [X] T033 [P] [US3] Add integration coverage for recent-message windowing in `tests/integration/test_get_session.py`
- [X] T034 [P] [US3] Add unit coverage for session detail assembly and latest-change rules in `tests/unit/test_get_session.py`

### Implementation for User Story 3

- [X] T035 [US3] Implement session detail and recent-message window queries in `src/obsidian_mcp/repositories/message_repository.py`
- [X] T036 [US3] Implement `get_session` assembly and window enforcement in `src/obsidian_mcp/services/session_service.py`
- [X] T037 [US3] Implement the `get_session` MCP tool handler in `src/obsidian_mcp/mcp_server.py`

**Checkpoint**: All user stories should now be independently functional.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Finalize operational readiness, documentation, and repository-wide validation.

- [X] T038 [P] Add structured lifecycle logging and retryable conflict reporting in `src/obsidian_mcp/app.py`
- [X] T039 [P] Add observability assertions for agent, persistence, and vault-write flows in `tests/integration/test_observability.py`
- [X] T040 [P] Align verification steps and documented commands in `specs/001-obsidian-mcp-api/quickstart.md`
- [X] T041 [P] Review plan and spec references for non-container deployment scope in `specs/001-obsidian-mcp-api/plan.md`
- [X] T042 Run `uv sync`, `uv run ruff check`, `uv run ruff format --check`, and `uv run pytest --cov=src --cov-report=term-missing --cov-fail-under=90` from `pyproject.toml`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies, can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion and blocks all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational completion, defines the MVP
- **User Story 2 (Phase 4)**: Depends on User Story 1 persistence and message flow being in place
- **User Story 3 (Phase 5)**: Depends on User Story 1 persistence and benefits from User Story 2 session reads
- **Polish (Phase 6)**: Depends on all targeted user stories being complete

### User Story Dependencies

- **US1**: No dependency on other user stories after Foundational
- **US2**: Depends on US1 session creation and message persistence
- **US3**: Depends on US1 stored messages and latest change summaries

### Within Each User Story

- Tests MUST be written and fail before implementation
- Repository work precedes service orchestration
- Services precede MCP handlers
- Story-specific functionality must be complete before moving to the next priority

### Parallel Opportunities

- `T003` and `T004` can run in parallel after `T001`
- `T006` through `T014` can run in parallel once `T005` and `T009` set the shared interfaces
- All tests within a user story marked `[P]` can run in parallel
- Repository tasks within US1 can run in parallel before service work
- Polish tasks `T038` to `T041` can run in parallel before final validation `T042`

---

## Parallel Example: User Story 1

```bash
# Launch all User Story 1 tests together:
Task: "Add contract coverage for send_message creation flow in tests/contract/test_send_message.py"
Task: "Add integration coverage for new-session creation and empty change summaries in tests/integration/test_send_message_create_session.py"
Task: "Add unit coverage for title rules, validation, and default change summaries in tests/unit/test_send_message_create.py"

# Launch repository work together after the tests fail:
Task: "Implement session creation persistence and timestamps in src/obsidian_mcp/repositories/session_repository.py"
Task: "Implement message append and latest change summary persistence in src/obsidian_mcp/repositories/message_repository.py"
```

## Parallel Example: User Story 2

```bash
# Launch all User Story 2 tests together:
Task: "Add contract coverage for list_sessions summaries in tests/contract/test_list_sessions.py"
Task: "Add integration coverage for continuation and preview ordering in tests/integration/test_session_continuation.py"
Task: "Add unit coverage for session ordering and preview updates in tests/unit/test_list_sessions.py"
```

## Parallel Example: User Story 3

```bash
# Launch all User Story 3 tests together:
Task: "Add contract coverage for get_session in tests/contract/test_get_session.py"
Task: "Add integration coverage for recent-message windowing in tests/integration/test_get_session.py"
Task: "Add unit coverage for session detail assembly and latest-change rules in tests/unit/test_get_session.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. Validate the new-session flow independently with contract, integration, and unit coverage
5. Demo or review the MVP before expanding scope

### Incremental Delivery

1. Deliver the new-session flow in US1
2. Add resumable session listing and continuation in US2
3. Add session inspection and recent context in US3
4. Finish with packaging, documentation, logging, and full validation in Phase 6

### Parallel Team Strategy

1. One developer can own storage and vault foundations while another prepares models and tests
2. After Phase 2, US1 remains the first priority and should finish before other stories branch off
3. Once US1 lands, US2 and US3 can proceed in parallel with minimal file conflicts outside `mcp_server.py` and `session_service.py`

---

## Notes

- Every task includes an exact file path and follows the required checklist format
- Total tasks: 42
- User story tasks are independently testable and ordered by business priority
- MVP scope is Phase 3, User Story 1 only
- Final validation is centralized in `T042` after observability and documentation updates
