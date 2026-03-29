# MCP Tool Contracts: Obsidian MCP Session API

## Overview

The service exposes three MCP operations:
- `send_message`
- `list_sessions`
- `get_session`

All request and response payloads are strongly typed and validated before processing.

## `send_message`

Purpose: Create a new session or continue an existing session, apply allowed note changes, and
return the latest reply plus change summary.

Request fields:
- `session_id` optional string
- `title` required for new sessions, ignored for existing sessions
- `message` required non-empty string

Success response fields:
- `session_id`
- `status` with successful completion value
- `reply`
- `changes.created`
- `changes.updated`
- `changes.deleted`

Failure expectations:
- Invalid input returns a documented validation error
- Missing session returns a session-not-found error
- Backend unavailability returns a backend-unavailable error
- Overlapping writes for the same session return a retryable conflict-style error

## `list_sessions`

Purpose: Return resumable sessions in most-recently-updated order.

Request fields:
- none

Success response fields:
- `sessions[]`
  - `session_id`
  - `title`
  - `updated_at`
  - `preview`

Behavior expectations:
- Sessions are ordered by `updated_at` descending
- Only summary fields are returned

## `get_session`

Purpose: Return one session with recent context and the latest change summary.

Request fields:
- `session_id` required string

Success response fields:
- `session_id`
- `title`
- `created_at`
- `updated_at`
- `preview`
- `recent_messages[]`
  - `role`
  - `content`
- `changes.created`
- `changes.updated`
- `changes.deleted`

Behavior expectations:
- `recent_messages` is always present
- returned messages are capped to the configured recent-history window
- `changes` reflects only the latest successful `send_message`
