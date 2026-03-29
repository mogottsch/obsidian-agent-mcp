# Research: Obsidian MCP Session API

## Decision: Use a Python 3.11+ MCP service managed with `uv`

Rationale: The constitution requires Python and `uv`, and the feature is a stateful backend with
strong schema, persistence, and filesystem-safety requirements that fit Python well.

Alternatives considered:
- A non-Python implementation: rejected because it conflicts with the constitution and existing
  project direction.
- Mixed tooling for environments and dependencies: rejected because it weakens reproducibility.

## Decision: Use the official MCP Python SDK for the exposed tool surface

Rationale: The feature is defined as an MCP-facing service with three operations. Using the MCP SDK
keeps the protocol boundary aligned with the product contract while avoiding a second public API
layer.

Alternatives considered:
- A custom HTTP API: rejected because it would duplicate protocol concerns and diverge from the MCP
  interface expected by the feature.
- A CLI-only surface: rejected because the deployment model is a long-running service.

## Decision: Persist sessions in SQLite using WAL mode

Rationale: SQLite gives durable structured storage, straightforward ordering and lookup queries,
and simpler operational overhead than a separate database for a single-service deployment.

Alternatives considered:
- JSON files per session: rejected because ordering, concurrency, and partial-history reads become
  fragile.
- PostgreSQL: viable later for multi-instance scale, but unnecessary complexity for v1.

## Decision: Model all boundaries with Pydantic and convert persistence rows immediately

Rationale: The constitution requires Pydantic everywhere and strong typing. Converting rows and
external payloads immediately prevents untyped data from leaking through the system.

Alternatives considered:
- Dataclass-only domain models: rejected because they weaken validation at boundaries.
- Passing raw dictionaries between layers: rejected because it violates the constitution.

## Decision: Reject overlapping writes for the same session

Rationale: The clarified product rule is reject-and-retry for overlapping writes on the same
session. This keeps behavior deterministic and reduces vault corruption risk.

Alternatives considered:
- Last-write-wins: rejected because it can silently discard a prior update.
- Per-session queueing: rejected for v1 because it complicates retry semantics and observability.

## Decision: Use atomic vault writes with protected-path enforcement

Rationale: The feature edits user notes, so writes must remain safe and auditable. Temp-file write,
flush, fsync, and atomic replace provide the right minimum safety model.

Alternatives considered:
- Direct in-place writes: rejected because they risk partial corruption.
- Broad write access to the full vault: rejected because internal folders must remain blocked.

## Decision: Test with unit, integration, and contract layers under a >=90% coverage gate

Rationale: The constitution requires strong coverage and test-first behavior. The feature has three
public operations plus persistence and vault boundaries, so all three test levels are needed.

Alternatives considered:
- Unit tests only: rejected because it would not validate the MCP, DB, and vault boundaries.
- Manual verification only: rejected because it violates the constitution.

## Risks to Track

- Agent invocation failures must map cleanly to retryable or terminal error categories.
- Dual-write sequencing must avoid filesystem success with database failure, or the reverse.
- Delete semantics must remain conservative and explicit.
- Protected-path policy must reject traversal, symlink escapes, and sync internals consistently.
- If the project later requires multiple service instances, SQLite and in-process locking will need
  to evolve.
