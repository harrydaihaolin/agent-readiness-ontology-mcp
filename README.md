# agent-readiness-ontology-mcp

MCP server that exposes the agent-readiness ontology **bootstrap** tools (and
in M4, the runtime data/logic/action tools) to coding agents like Claude
Desktop, Cursor, and aider.

## Install

```bash
pip install agent-readiness-ontology-mcp
```

## Tools (M1 — bootstrap category)

- `bootstrap_init(path, profile)` — scaffold an empty ontology/ from the starter template.
- `bootstrap_propose_object_instances(path, object_type)` — propose Object Type instances.
- `bootstrap_propose_link_instances(path, link_type, min_ratified_pct=0.8)` — propose Link instances.
- `bootstrap_propose_interface_claims(path, interface)` — evaluate Interface satisfaction.
- `bootstrap_propose_function_implementations(path, function_type)` — generate Function stubs.
- `bootstrap_propose_action_intent_types(path, scope='all')` — detect Actions / declare Intents.

Runtime tool categories (data / logic / action) ship in M4.

## Layering

Per the architecture-of-record: CLI → MCP → Skills → Agents. Every tool
here has a 1:1 CLI counterpart in `agent-readiness ontology bootstrap …` /
`agent-readiness ontology …`. The CLI is the source of truth; the MCP
server is a thin contract over it.

## Local dev

```bash
make dev    # pip install -e .[dev]
make test
make lint
```
