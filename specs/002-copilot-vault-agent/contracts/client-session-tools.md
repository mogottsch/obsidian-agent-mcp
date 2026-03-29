# Contract: Client Session MCP Tools

## Overview

The public MCP server exposes three client-facing operations:
- `send_message`
- `list_sessions`
- `get_session`

These operations are session-oriented and do not directly expose raw vault-manipulation tools to
external clients.

## `send_message`

Purpose: Start or continue a session, run the Copilot-backed vault workflow, and return the latest
reply plus actual change summary.

Request fields:
- `session_id` optional string
- `title` required for new sessions, ignored for continued sessions
- `message` required non-empty string

Success response fields:
- `session_id`
- `status`
- `reply`
- `changes.created`
- `changes.updated`
- `changes.deleted`

Behavior expectations:
- creates a session when `session_id` is omitted
- resumes a persisted Copilot-backed session when `session_id` is supplied
- reports only actual vault mutations from the latest run

## `list_sessions`

Purpose: Return resumable sessions ordered by latest activity.

Success response fields:
- `sessions[]`
  - `session_id`
  - `title`
  - `updated_at`
  - `preview`

## `get_session`

Purpose: Return one session with recent messages and the latest change summary.

Request fields:
- `session_id` required string

Success response fields:
- `session_id`
- `title`
- `created_at`
- `updated_at`
- `preview`
- `recent_messages[]`
- `changes.created`
- `changes.updated`
- `changes.deleted`
