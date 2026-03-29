# Research: Copilot Vault Agent

## Decision: Use the GitHub Copilot Python SDK as the only agent integration surface

Rationale: The feature intent is explicitly a Copilot SDK based agent running against the vault.
Using the SDK preserves structured session management and avoids brittle parsing of raw CLI output.

Alternatives considered:
- Spawn the GitHub Copilot CLI directly per request. Rejected because it weakens session continuity
  and bypasses SDK-level lifecycle management.
- Use an internal mock or text-only backend. Rejected because it does not satisfy the feature
  intent.

## Decision: Maintain one long-lived Copilot client and resume per-session Copilot execution

Rationale: A long-lived client avoids repeated startup overhead, while persisted session identifiers
allow stateful continuation across requests and restarts.

Alternatives considered:
- Fresh Copilot client and session on every request. Rejected because it breaks the intended
  stateful workflow.
- Keep live in-memory session objects only. Rejected because restart recovery would be poor.

## Decision: Use the configured vault as the Copilot working directory

Rationale: The user clarified that the Obsidian vault should be treated as a filesystem working
directory, not as a second tool protocol surface. This keeps the architecture aligned with how the
Copilot SDK and wrapped CLI already operate.

Alternatives considered:
- Expose a dedicated internal MCP server for vault tools. Rejected because the user explicitly
  rejected that architecture.
- Let Copilot call the public client-facing MCP tools. Rejected because it conflates external API
  operations with internal vault manipulation.

## Decision: Record change summaries from before-and-after vault snapshots, never from model text

Rationale: Deterministic change reporting is still required, but the direct-filesystem design means
the server must observe results from the vault state itself. A per-run snapshot diff keeps the
execution model direct while still producing a precise created, updated, and deleted summary.

Alternatives considered:
- Parse assistant replies for file paths. Rejected because it is non-deterministic.
- Server-mediated write wrappers. Rejected because they reintroduce the architecture the user
  rejected.

## Decision: Allow Copilot's native filesystem workflow, but deny protected paths through permission checks

Rationale: The user wants direct working-directory execution, so the server should not replace the
native tool flow. It should instead enforce path safety where the SDK exposes permission hooks and
derive change reporting from observed filesystem effects.

Alternatives considered:
- Deny all native write or shell tools. Rejected because it would prevent the requested direct
  coding-agent behavior.

## Decision: Persist sessions, messages, backend session ids, and per-run journals in SQLite

Rationale: The service needs resumable client sessions, association to Copilot-backed execution,
and run-scoped change reporting. SQLite is sufficient for the single-instance deployment model.

Alternatives considered:
- Flat files for sessions. Rejected because run-level auditing and ordering become fragile.
- External database service. Rejected as unnecessary for v1 scope.

## Risks to Track

- Copilot SDK behavior may change because it wraps an evolving CLI and preview APIs.
- Permission flows must be tested against the real SDK to ensure denied built-in tools cannot be
  used as a fallback path.
- Resuming Copilot-backed sessions may require additional stability work if backend events replay or
  duplicate.
- Auth expiry must fail fast and clearly before mutating workflows begin.
