# Feature Specification: Obsidian MCP Session API

**Feature Branch**: `001-obsidian-mcp-api`  
**Created**: 2026-03-28  
**Status**: Draft  
**Input**: User description: "take from @SPEC.md"

## Clarifications

### Session 2026-03-28

- Q: How should the system handle concurrent write requests for the same session? -> A: Reject overlapping writes for the same session and require the client to retry.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Start an Editing Session (Priority: P1)

As a client application, I want to send a message without an existing session so the service can
start a new conversation, make allowed note changes, and return the result in one response.

**Why this priority**: This is the core value of the feature. Without session creation and a
completed reply, the service does not provide usable note-editing workflow.

**Independent Test**: Send a valid message with a title and no session identifier, then confirm a
new session is created, a reply is returned, and the response includes the latest file-change
summary.

**Acceptance Scenarios**:

1. **Given** a client sends a non-empty message and a title without a session identifier, **When**
   the request is accepted, **Then** the system creates a new session, applies allowed note
   changes automatically, and returns the session identifier, reply, status, and change summary.
2. **Given** a valid new-session request that results in no file changes, **When** the response is
   returned, **Then** the system still reports success and includes an empty change summary.

---

### User Story 2 - Resume and Review Sessions (Priority: P2)

As a client application, I want to list resumable sessions and continue an existing one so I can
pick up prior work without losing context.

**Why this priority**: Reusability and continuity are essential once session creation exists, but
they depend on the initial session flow working first.

**Independent Test**: Create at least one session, request the session list, then send a follow-up
message using an existing session identifier and confirm the conversation continues successfully.

**Acceptance Scenarios**:

1. **Given** one or more existing sessions, **When** the client requests the session list, **Then**
   the system returns resumable sessions with summary information ordered by most recent activity.
2. **Given** an existing session identifier, **When** the client sends a follow-up message,
   **Then** the system continues that session and returns the latest reply and change summary for
   that message.

---

### User Story 3 - Inspect Recent Session Context (Priority: P3)

As a client application, I want to fetch one session with recent message history and the most
recent change summary so I can show context to users before continuing work.

**Why this priority**: Session inspection improves usability and trust, but the system can still
deliver basic value without it.

**Independent Test**: Request a known session by identifier and confirm the response includes the
session metadata, recent messages, and the most recent change summary.

**Acceptance Scenarios**:

1. **Given** a valid session identifier, **When** the client requests session details, **Then** the
   system returns the session metadata, recent messages, and the latest change summary.

### Edge Cases

- What happens when a client sends an empty message for a new or existing session?
- How does the system respond when a client tries to continue or inspect a session that does not
  exist?
- What happens when the assistant completes a request without creating, updating, or deleting any
  files?
- How does the system behave when a requested note change targets protected internal vault or sync
  locations?
- How does the system respond when concurrent write requests target the same session at the same
  time?
- What happens when a session has more messages than the returned recent-history limit?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST create a new session when a client sends a non-empty message without
  a session identifier and provides a title for the new session.
- **FR-002**: The system MUST continue an existing session when a client sends a non-empty message
  with a valid session identifier.
- **FR-003**: The system MUST require a title when creating a new session and MUST ignore any title
  value sent while continuing an existing session.
- **FR-004**: The system MUST return, for every successful message request, the session identifier,
  completion status, assistant reply, and a change summary containing created, updated, and deleted
  file paths.
- **FR-005**: The system MUST always include a change summary in the message response, even when no
  files were changed.
- **FR-006**: The system MUST provide a session-list operation that returns resumable sessions with
  session identifier, title, latest update time, and preview text, ordered by most recent update
  first.
- **FR-007**: The system MUST provide a session-detail operation that returns a session's
  identifier, title, creation time, latest update time, preview text, recent messages, and latest
  change summary.
- **FR-008**: The system MUST limit returned session history to a fixed recent-message window while
  always including the most recent change summary.
- **FR-009**: The system MUST ensure that the change summary returned by session-detail and
  message-send operations reflects only the latest message operation, not the full lifetime of the
  session.
- **FR-010**: The system MUST reject invalid requests with a clear failure status and a documented
  error category.
- **FR-011**: The system MUST not allow clients to choose the underlying model, vault location, or
  permission scope used to fulfill requests.
- **FR-012**: The system MUST operate on exactly one preconfigured vault and MUST apply allowed
  note changes automatically under server policy.
- **FR-013**: The system MUST protect internal vault and sync locations from modification through
  this feature.
- **FR-014**: Sessions MUST remain resumable over time and MUST not require an explicit close or
  archive action in this feature version.
- **FR-015**: The system MUST reject overlapping write requests for the same session with a clear
  retryable failure response instead of processing them concurrently.

### Non-Functional Requirements

- **NFR-001**: Validation rules for required, optional, and constrained inputs and outputs MUST be
  explicit and consistently enforced.
- **NFR-002**: Operational visibility MUST make it possible to trace session creation, session
  continuation, session lookup, agent-call outcomes, persistence operations, vault-write outcomes,
  and retryable write conflicts.
- **NFR-003**: Automated test coverage MUST include unit coverage for session rules and boundary
  behaviors, plus integration coverage for message sending, session retrieval, session listing, and
  protected-path enforcement.
- **NFR-004**: Successful message requests SHOULD complete quickly enough that users experience the
  interaction as responsive during normal operation.
- **NFR-005**: File changes MUST be applied safely so that successful writes do not leave partial
  or corrupt note contents behind.

### Key Entities *(include if feature involves data)*

- **Session**: A resumable conversation record identified by a session identifier, with a title,
  creation time, latest update time, preview text, recent messages, and the latest change summary;
  it must always belong to the single configured vault context.
- **Message**: A user or assistant entry within a session, with a role and text content; user
  messages must be non-empty and recent message history is capped in returned views.
- **Change Summary**: A compact record of files created, updated, and deleted by the latest message
  operation; it must always be present in successful message responses and session details.
- **Session Summary**: A lightweight view used for listing resumable sessions, containing session
  identifier, title, latest update time, and preview text.
- **Error**: A failure response containing a stable error category and human-readable message for
  invalid input, missing sessions, backend availability problems, or unexpected failures.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of valid new-session requests return a new session identifier, reply, status,
  and change summary in a single response.
- **SC-002**: 100% of valid follow-up requests using an existing session identifier continue the
  intended session without creating a duplicate session.
- **SC-003**: 100% of successful message requests return a change summary, including cases where no
  files were modified.
- **SC-004**: 100% of requests targeting missing sessions return a clear failure response rather
  than an incomplete or misleading success result.
- **SC-005**: 100% of attempted writes to protected internal vault or sync locations are rejected
  without modifying protected content.
- **SC-006**: In normal operation, users can retrieve session lists and session details in under 1
  second, and successful message requests return a completed result within 5 seconds when no
  extended assistant processing is required.

## Assumptions

- The primary consumer is another application that can store and reuse session identifiers between
  calls.
- The feature is limited to one configured Obsidian vault for this release.
- Users expect note edits to be applied automatically after each successful message request.
- This release does not include explicit session closing, session archiving, or full historical
  diffs of all prior changes.
- Container packaging and orchestration artifacts are not part of this feature release.
- Only a recent subset of messages is needed when retrieving session details.
