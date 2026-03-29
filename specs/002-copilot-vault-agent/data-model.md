# Data Model: Copilot Vault Agent

## Session

Purpose: Represents one resumable client conversation tied to a configured vault and a Copilot
backend session.

Fields:
- `session_id`: stable public session identifier
- `copilot_session_id`: stable backend session identifier associated with the Copilot SDK
- `title`: client-provided title for new sessions
- `created_at`: creation timestamp
- `updated_at`: last successful run timestamp
- `preview`: short summary from the latest assistant reply

Validation rules:
- `session_id` must be unique
- `copilot_session_id` must be unique and persist across resumed requests
- `title` must be non-empty for new sessions

State transitions:
- `new` -> created after first valid request
- `active` -> updated on successful follow-up runs
- no explicit closed state in v1

## Message

Purpose: Stores user and assistant messages associated with one session.

Fields:
- `message_id`
- `session_id`
- `role`
- `content`
- `created_at`

Validation rules:
- user message content must be non-empty
- assistant content is stored exactly as returned by the agent workflow

## Run

Purpose: Represents one message execution against the Copilot agent and configured vault working directory.

Fields:
- `run_id`: stable identifier for a single request execution
- `session_id`: parent session identifier
- `message_id`: initiating user message identifier
- `started_at`
- `completed_at`
- `status`: running, done, or error
- `backend_status`: Copilot execution outcome summary

Validation rules:
- every `send_message` call creates exactly one run record
- only one active write run can exist per session at a time

## Change Summary

Purpose: Compact summary of created, updated, and deleted files for the latest completed run.

Fields:
- `session_id`
- `run_id`
- `created`
- `updated`
- `deleted`
- `recorded_at`

Validation rules:
- reflects only actual applied vault mutations from that run
- always present in successful message responses, including empty lists when nothing changed

Derivation rules:
- compute from a before-and-after snapshot of permitted vault files for one run
- ignore protected paths in both snapshots
- classify a new path as created, a missing path as deleted, and a changed hash as updated

## Error

Purpose: Stable failure payload for invalid input, missing sessions, backend unavailability,
protected-path access, and retryable session conflicts.

Fields:
- `code`
- `message`

Validation rules:
- codes must map to documented failure categories
- retryable conflicts must be distinguishable from permanent failures
