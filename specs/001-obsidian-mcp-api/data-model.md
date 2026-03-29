# Data Model: Obsidian MCP Session API

## Session

Purpose: Represents one resumable conversation tied to the configured vault.

Fields:
- `session_id`: stable unique identifier for the session
- `title`: caller-provided title required only at creation time
- `created_at`: creation timestamp
- `updated_at`: last successful message timestamp
- `preview`: short server-generated summary from the latest assistant reply
- `last_changes`: latest `ChangeSummary`

Relationships:
- One `Session` has many `Message` records
- One `Session` has one latest `ChangeSummary`

Validation rules:
- `session_id` must be unique
- `title` must be non-empty at creation time
- `preview` is server-generated and not caller-controlled

State transitions:
- `new` -> created after first valid `send_message`
- `active` -> updated after each successful follow-up message
- No closed or archived state in v1

## Message

Purpose: Represents a user or assistant message stored for recent session context.

Fields:
- `message_id`: stable unique identifier
- `session_id`: parent session identifier
- `role`: `user` or `assistant`
- `content`: message text
- `created_at`: message timestamp

Relationships:
- Many `Message` records belong to one `Session`

Validation rules:
- User message content must be non-empty
- Assistant messages are persisted exactly as returned for session continuity
- Returned message history is capped to a fixed server-side limit

## ChangeSummary

Purpose: Represents the created, updated, and deleted files from the latest successful message
operation.

Fields:
- `session_id`: parent session identifier
- `created`: list of vault-relative file paths created by the latest operation
- `updated`: list of vault-relative file paths updated by the latest operation
- `deleted`: list of vault-relative file paths deleted by the latest operation
- `recorded_at`: timestamp of the operation summary

Validation rules:
- Must always be present in successful `send_message` responses and `get_session`
- Lists must be deduplicated and normalized to vault-relative paths
- Protected internal paths can never appear in any list

## SessionSummary

Purpose: Lightweight list view for resumable sessions.

Fields:
- `session_id`
- `title`
- `updated_at`
- `preview`

Validation rules:
- Ordered by `updated_at` descending in list responses

## Error

Purpose: Stable failure payload for invalid input, missing sessions, backend issues, and retryable
write conflicts.

Fields:
- `code`: stable machine-readable category
- `message`: human-readable explanation

Validation rules:
- `code` must map to documented error behavior
- Retryable session-write conflicts must return a dedicated retryable error category or message

## Persistence Notes

- `sessions` table stores core session metadata
- `messages` table stores recent and historical messages with foreign key to `sessions`
- `session_change_summaries` table stores the latest successful `ChangeSummary` per session
- Per-session write locking must prevent overlapping writes for the same session
