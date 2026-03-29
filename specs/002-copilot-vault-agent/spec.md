# Feature Specification: Copilot Vault Agent

**Feature Branch**: `002-copilot-vault-agent`  
**Created**: 2026-03-28  
**Status**: Draft  
**Input**: User description: "the current implementation is wrong and not what i wanted. the intent was to expose a github copilot sdk based agent that runs on an obsidian vault via mcp. no idea what the fuck you did there, but it is super wrong. so mcp server with the tools we have rn. gh copilot sdk (which just wraps gh copilot cli, which is agentic coding agent) runs on the obsidian vault to make changes read and do stuff."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Run Copilot Against a Vault (Priority: P1)

As an MCP client, I want to send a message to a server-backed GitHub Copilot agent so the agent can
inspect one configured Obsidian vault, make permitted note changes, and return both its reply and a
summary of what changed.

**Why this priority**: This is the core product intent. Without a real Copilot-backed vault agent,
the service does not deliver the requested behavior.

**Independent Test**: Start the MCP server with a configured vault, send a message that causes the
Copilot agent to read or edit notes, and confirm the response includes the reply and an accurate
change summary from the actual vault operations.

**Acceptance Scenarios**:

1. **Given** a running MCP server with access to one configured vault, **When** a client sends a
   valid message without a session identifier, **Then** the system starts a new session, runs the
   GitHub Copilot agent against that vault, applies permitted changes, and returns the session
   identifier, reply, status, and change summary.
2. **Given** a valid request that causes the agent to inspect notes without modifying them,
   **When** the response is returned, **Then** the system still reports success and includes an
   empty change summary.

---

### User Story 2 - Continue a Stateful Copilot Session (Priority: P2)

As an MCP client, I want to continue an existing Copilot-backed session and list resumable sessions
so the agent can maintain context across multiple vault interactions.

**Why this priority**: Stateful continuation is essential to making the Copilot agent useful for
multi-step vault work, but it depends on the core run-against-vault flow existing first.

**Independent Test**: Create a session, continue it with follow-up messages, and confirm the client
can list resumable sessions and continue the same session context.

**Acceptance Scenarios**:

1. **Given** one or more existing sessions, **When** the client requests the session list, **Then**
   the system returns resumable sessions with summary information ordered by most recent activity.
2. **Given** an existing session identifier, **When** the client sends a follow-up message,
   **Then** the system continues the same Copilot-backed session and returns the latest reply and
   last-operation change summary.

---

### User Story 3 - Inspect Recent Session Context (Priority: P3)

As an MCP client, I want to fetch one session with recent messages and the latest change summary so
I can review what the Copilot agent just did in the vault before sending another instruction.

**Why this priority**: Session inspection improves trust and recoverability, but it builds on the
core agent execution and continuation behavior.

**Independent Test**: Request a known session and confirm the response includes metadata, recent
messages, and the latest vault change summary from the most recent agent run.

**Acceptance Scenarios**:

1. **Given** a valid session identifier, **When** the client requests session details, **Then** the
   system returns session metadata, recent messages, and the latest change summary.

### Edge Cases

- What happens when a client sends an empty message?
- How does the system respond when a session identifier does not exist?
- What happens when GitHub Copilot returns a reply but performs no vault changes?
- How does the system behave when the agent attempts to read or write protected internal vault
  paths?
- What happens when overlapping write requests target the same session?
- How does the system behave when the Copilot backend is unavailable or authentication has expired?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST expose MCP operations for sending a message, listing sessions, and
  retrieving one session.
- **FR-002**: The system MUST create a new session when a client sends a non-empty message without
  a session identifier and provides a title.
- **FR-003**: The system MUST continue an existing session when a client sends a non-empty message
  with a valid session identifier.
- **FR-004**: The system MUST execute the session workflow through the GitHub Copilot SDK so the
  vault-oriented work is performed by the Copilot-backed agent rather than an internal placeholder
  workflow.
- **FR-005**: The system MUST run the Copilot agent against exactly one configured Obsidian vault
  and MUST not allow clients to choose the vault path, model, or permission scope at request time.
- **FR-006**: The system MUST allow the Copilot agent to read permitted vault content and make
  permitted vault changes directly within the configured vault working directory.
- **FR-007**: The system MUST apply and report vault changes based on the actual filesystem changes
  the Copilot agent performed during the request.
- **FR-008**: The system MUST return, for every successful message request, the session identifier,
  completion status, assistant reply, and a change summary containing created, updated, and deleted
  file paths.
- **FR-009**: The system MUST always include a change summary in the message response, even when no
  files were changed.
- **FR-010**: The system MUST provide a session-list operation that returns resumable sessions with
  session identifier, title, latest update time, and preview text ordered by most recent update.
- **FR-011**: The system MUST provide a session-detail operation that returns a session's
  identifier, title, creation time, latest update time, preview text, recent messages, and latest
  change summary.
- **FR-012**: The system MUST limit returned session history to a fixed recent-message window while
  always including the latest change summary.
- **FR-013**: The system MUST ensure that the change summary reflects only the latest message
  operation, not the full lifetime of the session.
- **FR-014**: The system MUST reject invalid requests with a clear failure status and documented
  error category.
- **FR-015**: The system MUST protect internal vault and sync locations from read and write access
  through this feature.
- **FR-016**: The system MUST reject overlapping write requests for the same session with a clear
  retryable failure response instead of processing them concurrently.
- **FR-017**: Sessions MUST remain resumable over time and MUST not require an explicit close or
  archive action in this feature version.

### Non-Functional Requirements

- **NFR-001**: Validation rules for required, optional, and constrained inputs and outputs MUST be
  explicit and consistently enforced.
- **NFR-002**: Operational visibility MUST make it possible to trace Copilot session startup,
  message execution, tool usage, persistence operations, vault reads, vault writes, and retryable
  conflicts.
- **NFR-003**: Automated test coverage MUST include unit, contract, and integration coverage for
  MCP request handling, Copilot-backed session flow, persistence, protected-path enforcement, and
  change-summary reporting.
- **NFR-004**: The system MUST surface Copilot backend failures quickly enough that clients receive
  a clear success or failure result for ordinary requests without indefinite waiting.
- **NFR-005**: File changes MUST be applied safely so that successful writes do not leave partial
  or corrupt note contents behind.

### Key Entities *(include if feature involves data)*

- **Session**: A resumable conversation tied to a configured vault and a Copilot-backed execution
  context, with a session identifier, title, timestamps, preview text, recent messages, and latest
  change summary.
- **Message**: A stored user or assistant message within a session, with a role, content, and
  timestamp.
- **Change Summary**: A compact record of files created, updated, and deleted during the latest
  message operation.
- **Run Snapshot Diff**: A before-and-after filesystem comparison for one run that determines the
  created, updated, and deleted vault-relative paths attributed to that run.
- **Error**: A failure response with a stable error category and human-readable message for invalid
  input, missing sessions, backend unavailability, permission violations, or unexpected failures.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of valid new-session requests run through the GitHub Copilot-backed workflow and
  return a session identifier, reply, status, and change summary in one response.
- **SC-002**: 100% of successful requests that create, update, or delete notes report the same
  created, updated, and deleted file paths that were actually applied in the vault.
- **SC-003**: 100% of valid follow-up requests using an existing session identifier continue the
  intended session instead of creating a duplicate session.
- **SC-004**: 100% of attempts to access protected internal vault or sync paths are rejected
  without exposing or modifying protected content.
- **SC-005**: 100% of overlapping write requests for the same session receive a retryable failure
  response instead of concurrent execution.

## Assumptions

- The runtime environment can authenticate the GitHub Copilot SDK and its wrapped CLI flow before
  requests are served.
- The server continues to expose the existing client-facing MCP session tool surface, and the main
  correction is how the backend agent executes work in the vault working directory.
- The feature remains scoped to one configured Obsidian vault for this release.
- The server is responsible for applying vault safety rules even when the Copilot agent is the
  active execution engine.
- Container packaging, multi-vault support, and alternative agent backends are out of scope for
  this feature correction.
