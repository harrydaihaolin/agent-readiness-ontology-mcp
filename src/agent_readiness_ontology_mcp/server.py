"""MCP server exposing the ontology bootstrap tools.

Tool registry — every callable below is wired into the MCP Server via
``serve()`` in this module. Functions are kept small and synchronous; the
engine calls are bounded by the scanner library's own runtime budget.

All ``agent_readiness`` imports are lazy (inside the function bodies)
so the package imports cleanly even when the engine wheel is missing.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def bootstrap_init(path: str, profile: str = "workspace") -> dict[str, Any]:
    """Scaffold an empty ontology/ skeleton from the starter template.

    Args:
        path: Workspace root path.
        profile: 'workspace' (default), 'single-repo', or 'monorepo'.

    Returns:
        ``{"files_written": int, "profile": str, "skipped_due_to_profile": [...]}``
    """
    from agent_readiness.ontology.bootstrap import init_ontology

    report = init_ontology(Path(path).expanduser().resolve(), profile=profile)
    return {
        "files_written": report.files_written,
        "profile": report.profile,
        "skipped_due_to_profile": report.skipped_due_to_profile,
    }


def bootstrap_propose_object_instances(path: str, object_type: str) -> dict[str, Any]:
    """Propose Object Type instances from observed workspace signals.

    ``object_type`` is one of: ``Repo``, ``Library``, ``Protocol``, ``RulesPack``.
    """
    from agent_readiness.ontology.bootstrap import propose_object_instances

    env = propose_object_instances(
        workspace=Path(path).expanduser().resolve(),
        object_type=object_type,
    )
    return env.model_dump(mode="json")


def bootstrap_propose_link_instances(
    path: str,
    link_type: str,
    min_ratified_pct: float = 0.8,
) -> dict[str, Any]:
    """Propose Link instances. Refuses if Object instances haven't met the
    ratification threshold (default 80%)."""
    from agent_readiness.ontology.bootstrap import propose_link_instances

    env = propose_link_instances(
        workspace=Path(path).expanduser().resolve(),
        link_type=link_type,
        min_ratified_pct=min_ratified_pct,
    )
    return env.model_dump(mode="json")


def bootstrap_propose_interface_claims(path: str, interface: str) -> dict[str, Any]:
    """Evaluate the named Interface's satisfaction_proof against ratified Repos."""
    from agent_readiness.ontology.bootstrap import propose_interface_claims

    env = propose_interface_claims(
        workspace=Path(path).expanduser().resolve(),
        interface=interface,
    )
    return env.model_dump(mode="json")


def bootstrap_propose_function_implementations(
    path: str,
    function_type: str,
) -> dict[str, Any]:
    """Generate the Python stub for the named Function declaration."""
    from agent_readiness.ontology.bootstrap import propose_function_implementations

    env = propose_function_implementations(
        workspace=Path(path).expanduser().resolve(),
        function_type=function_type,
    )
    return env.model_dump(mode="json")


def bootstrap_propose_action_intent_types(
    path: str,
    scope: str = "all",
) -> dict[str, Any]:
    """Detect Actions from CI workflows; emit Intent templates."""
    from agent_readiness.ontology.bootstrap import propose_action_intent_types

    env = propose_action_intent_types(
        workspace=Path(path).expanduser().resolve(),
        scope=scope,
    )
    return env.model_dump(mode="json")


TOOL_REGISTRY: dict[str, Any] = {
    "bootstrap_init": bootstrap_init,
    "bootstrap_propose_object_instances": bootstrap_propose_object_instances,
    "bootstrap_propose_link_instances": bootstrap_propose_link_instances,
    "bootstrap_propose_interface_claims": bootstrap_propose_interface_claims,
    "bootstrap_propose_function_implementations": bootstrap_propose_function_implementations,
    "bootstrap_propose_action_intent_types": bootstrap_propose_action_intent_types,
}

_TOOL_DESCRIPTIONS: dict[str, str] = {
    "bootstrap_init": "Scaffold an empty ontology/ skeleton from the starter template.",
    "bootstrap_propose_object_instances": (
        "Propose Object Type instances from observed workspace signals."
    ),
    "bootstrap_propose_link_instances": (
        "Propose Link instances; refuses if Object ratification < threshold."
    ),
    "bootstrap_propose_interface_claims": (
        "Evaluate Interface satisfaction proofs against ratified Repos."
    ),
    "bootstrap_propose_function_implementations": (
        "Generate Python stubs for declared Function Types."
    ),
    "bootstrap_propose_action_intent_types": (
        "Detect Actions from CI workflows; emit Intent Type templates."
    ),
}


def serve(transport: str = "stdio") -> None:
    """Start the MCP server on the requested transport."""
    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError as exc:
        raise ImportError(
            "MCP support requires the 'mcp' package. Install with: "
            "pip install agent-readiness-ontology-mcp"
        ) from exc

    server = FastMCP("agent-readiness-ontology-mcp")

    @server.tool(name="bootstrap_init")
    def bootstrap_init_tool(path: str, profile: str = "workspace") -> str:
        """Scaffold an empty ontology/ skeleton from the starter template."""
        return json.dumps(bootstrap_init(path, profile=profile), indent=2)

    @server.tool(name="bootstrap_propose_object_instances")
    def bootstrap_propose_object_instances_tool(path: str, object_type: str) -> str:
        """Propose Object Type instances from observed workspace signals."""
        return json.dumps(bootstrap_propose_object_instances(path, object_type), indent=2)

    @server.tool(name="bootstrap_propose_link_instances")
    def bootstrap_propose_link_instances_tool(
        path: str,
        link_type: str,
        min_ratified_pct: float = 0.8,
    ) -> str:
        """Propose Link instances; refuses if Object ratification < threshold."""
        return json.dumps(
            bootstrap_propose_link_instances(path, link_type, min_ratified_pct=min_ratified_pct),
            indent=2,
        )

    @server.tool(name="bootstrap_propose_interface_claims")
    def bootstrap_propose_interface_claims_tool(path: str, interface: str) -> str:
        """Evaluate Interface satisfaction proofs against ratified Repos."""
        return json.dumps(bootstrap_propose_interface_claims(path, interface), indent=2)

    @server.tool(name="bootstrap_propose_function_implementations")
    def bootstrap_propose_function_implementations_tool(path: str, function_type: str) -> str:
        """Generate Python stubs for declared Function Types."""
        return json.dumps(
            bootstrap_propose_function_implementations(path, function_type),
            indent=2,
        )

    @server.tool(name="bootstrap_propose_action_intent_types")
    def bootstrap_propose_action_intent_types_tool(path: str, scope: str = "all") -> str:
        """Detect Actions from CI workflows; emit Intent Type templates."""
        return json.dumps(
            bootstrap_propose_action_intent_types(path, scope=scope),
            indent=2,
        )

    if transport != "stdio":
        raise ValueError(f"unsupported transport: {transport!r}")
    server.run()


__all__ = [
    "TOOL_REGISTRY",
    "bootstrap_init",
    "bootstrap_propose_action_intent_types",
    "bootstrap_propose_function_implementations",
    "bootstrap_propose_interface_claims",
    "bootstrap_propose_link_instances",
    "bootstrap_propose_object_instances",
    "serve",
]
