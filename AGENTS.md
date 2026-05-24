# Agent guide — agent-readiness-ontology-mcp

MCP server exposing the workspace Ontology bootstrap + runtime tools.

## Canonical commands

- Install dev deps: `make dev`
- Run tests:        `make test`
- Lint:             `make lint`
- Run server:       `agent-readiness-ontology-mcp` (stdio transport)

## Contract

- **Headless-first.** Tool outputs are JSON dicts; never prompt. Errors raise typed exceptions.
- **CLI is the source of truth.** Every MCP tool here has a 1:1 CLI counterpart in `agent-readiness ontology …`. Don't add behavior here that isn't also exposed via CLI.
- **Lazy imports.** `agent_readiness` is imported inside tool functions so the package starts even if the engine wheel is missing.
- **Mutation safety.** All `bootstrap.*` tools that write files (init, propose_function_implementations, propose_action_intent_types) refuse to overwrite ratified atoms. Re-bootstrap is additive only.

## Do-not-touch

- `src/agent_readiness_ontology_mcp/server.py` — the tool registry shape (dict-returning callables) is the contract. Don't change call signatures without a major version bump.

## Adding a tool

1. Add a callable in `server.py` that takes JSON-serializable args and returns a JSON-serializable dict.
2. Register it in the MCP `Server` instance.
3. Add a unit test in `tests/test_server.py`.
4. Add a corresponding CLI subcommand in `agent-readiness` if one doesn't exist.
