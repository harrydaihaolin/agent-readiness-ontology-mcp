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


def list_object_types(path: str) -> dict[str, Any]:
    """Return ratified ObjectType declarations."""
    from agent_readiness.ontology.runtime import list_object_types as _impl

    return {"object_types": _impl(Path(path).expanduser().resolve())}


def query_objects(
    path: str,
    object_type: str,
    where: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Return ratified ObjectInstances filtered by type and optional property values."""
    from agent_readiness.ontology.runtime import query_objects as _impl

    return {
        "objects": _impl(
            Path(path).expanduser().resolve(),
            object_type=object_type,
            where=where,
        )
    }


def list_links(
    path: str,
    from_id: str | None = None,
    to_id: str | None = None,
    link_type: str | None = None,
) -> dict[str, Any]:
    """Return ratified LinkInstances filtered by from/to/type."""
    from agent_readiness.ontology.runtime import list_links as _impl

    return {
        "links": _impl(
            Path(path).expanduser().resolve(),
            from_id=from_id,
            to_id=to_id,
            link_type=link_type,
        )
    }


def get_object(path: str, object_id: str) -> dict[str, Any]:
    """Return a single ratified ObjectInstance by id."""
    from agent_readiness.ontology.runtime import get_object as _impl

    return {"object": _impl(Path(path).expanduser().resolve(), object_id)}


def list_interfaces(path: str) -> dict[str, Any]:
    """Return declared InterfaceType definitions."""
    from agent_readiness.ontology.runtime import list_interfaces as _impl

    return {"interfaces": _impl(Path(path).expanduser().resolve())}


def which_interfaces(path: str, object_id: str) -> dict[str, Any]:
    """Return interface claims for a ratified ObjectInstance."""
    from agent_readiness.ontology.runtime import which_interfaces as _impl

    return {
        "interfaces": _impl(Path(path).expanduser().resolve(), object_id)
    }


def list_functions(path: str) -> dict[str, Any]:
    """Return declared FunctionType definitions and implementation status."""
    from agent_readiness.ontology.runtime import list_functions as _impl

    return {"functions": _impl(Path(path).expanduser().resolve())}


def invoke_function(
    path: str,
    function_name: str,
    arguments: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Invoke an ontology function implementation."""
    from agent_readiness.ontology.runtime import invoke_function as _impl

    return {
        "result": _impl(
            Path(path).expanduser().resolve(),
            function_name,
            **(arguments or {}),
        )
    }


def apply_action(
    path: str,
    action_id: str,
    args: dict[str, Any] | None = None,
    dry_run: bool = True,
) -> dict[str, Any]:
    """Apply a declared ActionType (dry-run by default)."""
    from agent_readiness.ontology.runtime import apply_action as _impl

    return _impl(
        Path(path).expanduser().resolve(),
        action_id,
        args or {},
        dry_run=dry_run,
    )


def record_intent(
    path: str,
    intent_type: str,
    goal_args: dict[str, Any],
    started_by: str = "agent",
) -> dict[str, Any]:
    """Record a new cross-repo intent without executing steps."""
    from agent_readiness.ontology.runtime import record_intent as _impl

    return _impl(
        Path(path).expanduser().resolve(),
        intent_type,
        goal_args,
        started_by,
    )


def advance_intent(
    path: str,
    intent_id: str,
    step_id: str,
    dry_run: bool = True,
) -> dict[str, Any]:
    """Advance one intent step (dry-run by default)."""
    from agent_readiness.ontology.runtime import advance_intent as _impl

    return _impl(
        Path(path).expanduser().resolve(),
        intent_id,
        step_id,
        dry_run=dry_run,
    )


def query_intent(path: str, intent_id: str) -> dict[str, Any]:
    """Query consolidated intent state from the ledger."""
    from agent_readiness.ontology.runtime import query_intent as _impl

    return _impl(Path(path).expanduser().resolve(), intent_id)


def list_active_intents(path: str) -> dict[str, Any]:
    """List intents that still have pending steps."""
    from agent_readiness.ontology.runtime import list_active_intents as _impl

    return {"intents": _impl(Path(path).expanduser().resolve())}


def ontology_drift_propose_pr(
    path: str,
    manifest: str,
    dry_run: bool = True,
    skip_gh: bool = True,
) -> dict[str, Any]:
    """Compute drift then propose a PR against the manifest repo (dry-run by default)."""
    from agent_readiness.ontology.drift.detect import detect_drift
    from agent_readiness.ontology.drift.propose_pr import propose_pr_for_drift

    report = detect_drift(Path(path).expanduser().resolve())
    result = propose_pr_for_drift(
        report=report,
        manifest_repo=Path(manifest).expanduser().resolve(),
        dry_run=dry_run,
        skip_gh=skip_gh,
    )
    return {
        "severity_level": report.severity_level,
        "severity_score": report.severity_score,
        "pr_url": result.pr_url,
        "branch": result.branch,
        "yaml_diff": result.yaml_diff,
    }


def reason_over_ontology(
    path: str,
    rule_id: str | None = None,
    ontology_root: str | None = None,
) -> dict[str, Any]:
    """Run the deterministic forward chainer over the workspace ontology.

    Bundle C of the 2026-05-26 ontology-driven-agent design. Thin
    MCP wrapper around :func:`agent_readiness.ontology.reasoning.run_inference`
    — loads the ontology graph (from ``ontology_root`` when given,
    else ``<path>/ontology``, falling back to
    ``<path>/agent-readiness-manifest/ontology``), runs every
    registered inference evaluator (or the named one via
    ``rule_id``), and returns derived violations as a JSON envelope.

    Args:
        path: Workspace root. Used for ontology_root discovery when
            no explicit override is supplied.
        rule_id: Optional ``ontology.inference.<name>`` filter.
            When omitted every registered evaluator runs.
        ontology_root: Explicit override for the ontology directory.
            Use this when the workspace layout doesn't match either
            of the default discovery paths.

    Returns:
        ``{"ontology_root": str, "rule_filter": str | None,
        "registered_rules": list[str], "violations": list[dict]}``
        where each violation has ``rule_id``, ``detail``,
        ``severity``, and optionally ``subject_id`` (omitted when
        ``None`` so the envelope stays tight).

    The tool is read-only — it loads the ratified ontology and
    derives facts. It never mutates ``ontology/`` or any manifest.
    Agents that want to *act* on a derived violation should pipe the
    result into the regular ``apply_top_action`` flow once the
    corresponding ``ontology.inference.*`` YAML rule fires from a
    ``scan_repo`` invocation.
    """
    from agent_readiness.ontology import load_ontology
    from agent_readiness.ontology.reasoning import (
        REGISTRY,
        run_inference,
        violation_to_dict,
    )

    workspace = Path(path).expanduser().resolve()
    if ontology_root is not None:
        root = Path(ontology_root).expanduser().resolve()
    else:
        candidate_in_repo = workspace / "ontology"
        candidate_umbrella = workspace / "agent-readiness-manifest" / "ontology"
        if candidate_in_repo.is_dir():
            root = candidate_in_repo
        elif candidate_umbrella.is_dir():
            root = candidate_umbrella
        else:
            return {
                "ontology_root": None,
                "rule_filter": rule_id,
                "registered_rules": sorted(REGISTRY.evaluators.keys()),
                "violations": [],
                "warning": (
                    f"no ontology/ found at {candidate_in_repo} or "
                    f"{candidate_umbrella}; nothing to reason over"
                ),
            }

    ont = load_ontology(root)
    violations = run_inference(ont, rule_filter=rule_id)
    return {
        "ontology_root": str(root),
        "rule_filter": rule_id,
        "registered_rules": sorted(REGISTRY.evaluators.keys()),
        "violations": [violation_to_dict(v) for v in violations],
    }


TOOL_REGISTRY: dict[str, Any] = {
    "bootstrap_init": bootstrap_init,
    "bootstrap_propose_object_instances": bootstrap_propose_object_instances,
    "bootstrap_propose_link_instances": bootstrap_propose_link_instances,
    "bootstrap_propose_interface_claims": bootstrap_propose_interface_claims,
    "bootstrap_propose_function_implementations": bootstrap_propose_function_implementations,
    "bootstrap_propose_action_intent_types": bootstrap_propose_action_intent_types,
    "list_object_types": list_object_types,
    "query_objects": query_objects,
    "list_links": list_links,
    "get_object": get_object,
    "list_interfaces": list_interfaces,
    "which_interfaces": which_interfaces,
    "list_functions": list_functions,
    "invoke_function": invoke_function,
    "apply_action": apply_action,
    "record_intent": record_intent,
    "advance_intent": advance_intent,
    "query_intent": query_intent,
    "list_active_intents": list_active_intents,
    "ontology_drift_propose_pr": ontology_drift_propose_pr,
    "reason_over_ontology": reason_over_ontology,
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
    "list_object_types": "Return ratified ObjectType declarations.",
    "query_objects": (
        "Return ratified ObjectInstances filtered by type and optional property values."
    ),
    "list_links": "Return ratified LinkInstances filtered by from/to/type.",
    "get_object": "Return a single ratified ObjectInstance by id.",
    "list_interfaces": "Return declared InterfaceType definitions.",
    "which_interfaces": "Return interface claims for a ratified ObjectInstance.",
    "list_functions": (
        "Return declared FunctionType definitions and implementation status."
    ),
    "invoke_function": "Invoke an ontology function implementation.",
    "apply_action": "Apply a declared ActionType (dry-run by default).",
    "record_intent": "Record a new cross-repo intent without executing steps.",
    "advance_intent": "Advance one intent step (dry-run by default).",
    "query_intent": "Query consolidated intent state from the ledger.",
    "list_active_intents": "List intents that still have pending steps.",
    "ontology_drift_propose_pr": (
        "Compute drift then propose a PR against the manifest repo (dry-run by default)."
    ),
    "reason_over_ontology": (
        "Run the deterministic forward chainer over the workspace ontology graph; "
        "return derived violations (cycles, missing interface preconditions, version "
        "skew). Read-only — never mutates the manifest. Bundle C / agent-readiness "
        "v3.3.0."
    ),
}

_TOOL_SCHEMAS: dict[str, dict[str, Any]] = {
    "bootstrap_init": {
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "profile": {"type": "string", "default": "workspace"},
        },
        "required": ["path"],
    },
    "bootstrap_propose_object_instances": {
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "object_type": {"type": "string"},
        },
        "required": ["path", "object_type"],
    },
    "bootstrap_propose_link_instances": {
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "link_type": {"type": "string"},
            "min_ratified_pct": {"type": "number", "default": 0.8},
        },
        "required": ["path", "link_type"],
    },
    "bootstrap_propose_interface_claims": {
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "interface": {"type": "string"},
        },
        "required": ["path", "interface"],
    },
    "bootstrap_propose_function_implementations": {
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "function_type": {"type": "string"},
        },
        "required": ["path", "function_type"],
    },
    "bootstrap_propose_action_intent_types": {
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "scope": {"type": "string", "default": "all"},
        },
        "required": ["path"],
    },
    "list_object_types": {
        "type": "object",
        "properties": {"path": {"type": "string"}},
        "required": ["path"],
    },
    "query_objects": {
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "object_type": {"type": "string"},
            "where": {"type": "object"},
        },
        "required": ["path", "object_type"],
    },
    "list_links": {
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "from_id": {"type": "string"},
            "to_id": {"type": "string"},
            "link_type": {"type": "string"},
        },
        "required": ["path"],
    },
    "get_object": {
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "object_id": {"type": "string"},
        },
        "required": ["path", "object_id"],
    },
    "list_interfaces": {
        "type": "object",
        "properties": {"path": {"type": "string"}},
        "required": ["path"],
    },
    "which_interfaces": {
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "object_id": {"type": "string"},
        },
        "required": ["path", "object_id"],
    },
    "list_functions": {
        "type": "object",
        "properties": {"path": {"type": "string"}},
        "required": ["path"],
    },
    "invoke_function": {
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "function_name": {"type": "string"},
            "arguments": {"type": "object", "default": {}},
        },
        "required": ["path", "function_name"],
    },
    "apply_action": {
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "action_id": {"type": "string"},
            "args": {"type": "object", "default": {}},
            "dry_run": {"type": "boolean", "default": True},
        },
        "required": ["path", "action_id"],
    },
    "record_intent": {
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "intent_type": {"type": "string"},
            "goal_args": {"type": "object"},
            "started_by": {"type": "string", "default": "agent"},
        },
        "required": ["path", "intent_type", "goal_args"],
    },
    "advance_intent": {
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "intent_id": {"type": "string"},
            "step_id": {"type": "string"},
            "dry_run": {"type": "boolean", "default": True},
        },
        "required": ["path", "intent_id", "step_id"],
    },
    "query_intent": {
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "intent_id": {"type": "string"},
        },
        "required": ["path", "intent_id"],
    },
    "list_active_intents": {
        "type": "object",
        "properties": {"path": {"type": "string"}},
        "required": ["path"],
    },
    "ontology_drift_propose_pr": {
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "manifest": {"type": "string"},
            "dry_run": {"type": "boolean", "default": True},
            "skip_gh": {"type": "boolean", "default": True},
        },
        "required": ["path", "manifest"],
    },
    "reason_over_ontology": {
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "rule_id": {"type": "string"},
            "ontology_root": {"type": "string"},
        },
        "required": ["path"],
    },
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

    @server.tool(name="list_object_types")
    def list_object_types_tool(path: str) -> str:
        """Return ratified ObjectType declarations."""
        return json.dumps(list_object_types(path), indent=2)

    @server.tool(name="query_objects")
    def query_objects_tool(
        path: str,
        object_type: str,
        where: dict[str, Any] | None = None,
    ) -> str:
        """Return ratified ObjectInstances filtered by type and optional property values."""
        return json.dumps(query_objects(path, object_type, where=where), indent=2)

    @server.tool(name="list_links")
    def list_links_tool(
        path: str,
        from_id: str | None = None,
        to_id: str | None = None,
        link_type: str | None = None,
    ) -> str:
        """Return ratified LinkInstances filtered by from/to/type."""
        return json.dumps(
            list_links(path, from_id=from_id, to_id=to_id, link_type=link_type),
            indent=2,
        )

    @server.tool(name="get_object")
    def get_object_tool(path: str, object_id: str) -> str:
        """Return a single ratified ObjectInstance by id."""
        return json.dumps(get_object(path, object_id), indent=2)

    @server.tool(name="list_interfaces")
    def list_interfaces_tool(path: str) -> str:
        """Return declared InterfaceType definitions."""
        return json.dumps(list_interfaces(path), indent=2)

    @server.tool(name="which_interfaces")
    def which_interfaces_tool(path: str, object_id: str) -> str:
        """Return interface claims for a ratified ObjectInstance."""
        return json.dumps(which_interfaces(path, object_id), indent=2)

    @server.tool(name="list_functions")
    def list_functions_tool(path: str) -> str:
        """Return declared FunctionType definitions and implementation status."""
        return json.dumps(list_functions(path), indent=2)

    @server.tool(name="invoke_function")
    def invoke_function_tool(
        path: str,
        function_name: str,
        arguments: dict[str, Any] | None = None,
    ) -> str:
        """Invoke an ontology function implementation."""
        return json.dumps(
            invoke_function(path, function_name, arguments=arguments),
            indent=2,
        )

    @server.tool(name="apply_action")
    def apply_action_tool(
        path: str,
        action_id: str,
        args: dict[str, Any] | None = None,
        dry_run: bool = True,
    ) -> str:
        """Apply a declared ActionType (dry-run by default)."""
        return json.dumps(apply_action(path, action_id, args=args, dry_run=dry_run), indent=2)

    @server.tool(name="record_intent")
    def record_intent_tool(
        path: str,
        intent_type: str,
        goal_args: dict[str, Any],
        started_by: str = "agent",
    ) -> str:
        """Record a new cross-repo intent without executing steps."""
        return json.dumps(
            record_intent(path, intent_type, goal_args, started_by),
            indent=2,
        )

    @server.tool(name="advance_intent")
    def advance_intent_tool(
        path: str,
        intent_id: str,
        step_id: str,
        dry_run: bool = True,
    ) -> str:
        """Advance one intent step (dry-run by default)."""
        return json.dumps(
            advance_intent(path, intent_id, step_id, dry_run=dry_run),
            indent=2,
        )

    @server.tool(name="query_intent")
    def query_intent_tool(path: str, intent_id: str) -> str:
        """Query consolidated intent state from the ledger."""
        return json.dumps(query_intent(path, intent_id), indent=2)

    @server.tool(name="list_active_intents")
    def list_active_intents_tool(path: str) -> str:
        """List intents that still have pending steps."""
        return json.dumps(list_active_intents(path), indent=2)

    @server.tool(name="ontology_drift_propose_pr")
    def ontology_drift_propose_pr_tool(
        path: str,
        manifest: str,
        dry_run: bool = True,
        skip_gh: bool = True,
    ) -> str:
        """Compute drift then propose a PR against the manifest repo (dry-run by default)."""
        return json.dumps(
            ontology_drift_propose_pr(path, manifest, dry_run=dry_run, skip_gh=skip_gh),
            indent=2,
        )

    @server.tool(name="reason_over_ontology")
    def reason_over_ontology_tool(
        path: str,
        rule_id: str | None = None,
        ontology_root: str | None = None,
    ) -> str:
        """Run the deterministic forward chainer over the workspace ontology graph."""
        return json.dumps(
            reason_over_ontology(path, rule_id=rule_id, ontology_root=ontology_root),
            indent=2,
        )

    if transport != "stdio":
        raise ValueError(f"unsupported transport: {transport!r}")
    server.run()


__all__ = [
    "TOOL_REGISTRY",
    "_TOOL_DESCRIPTIONS",
    "_TOOL_SCHEMAS",
    "advance_intent",
    "apply_action",
    "bootstrap_init",
    "bootstrap_propose_action_intent_types",
    "bootstrap_propose_function_implementations",
    "bootstrap_propose_interface_claims",
    "bootstrap_propose_link_instances",
    "bootstrap_propose_object_instances",
    "get_object",
    "invoke_function",
    "list_active_intents",
    "list_functions",
    "list_interfaces",
    "list_links",
    "list_object_types",
    "ontology_drift_propose_pr",
    "query_intent",
    "query_objects",
    "reason_over_ontology",
    "record_intent",
    "serve",
    "which_interfaces",
]
