"""Server-level smoke tests. Tool implementations are exercised by the
scanner's bootstrap unit tests; here we only verify the MCP plumbing."""
from __future__ import annotations

from agent_readiness_ontology_mcp.server import TOOL_REGISTRY


def test_registry_has_six_bootstrap_tools():
    expected = {
        "bootstrap_init",
        "bootstrap_propose_object_instances",
        "bootstrap_propose_link_instances",
        "bootstrap_propose_interface_claims",
        "bootstrap_propose_function_implementations",
        "bootstrap_propose_action_intent_types",
    }
    assert expected.issubset(set(TOOL_REGISTRY))


def test_registry_has_eight_runtime_tools():
    runtime = {
        "list_object_types",
        "query_objects",
        "list_links",
        "get_object",
        "list_interfaces",
        "which_interfaces",
        "list_functions",
        "invoke_function",
    }
    assert runtime.issubset(set(TOOL_REGISTRY))
    assert len(TOOL_REGISTRY) >= 14


def test_registry_has_five_action_tools():
    action = {
        "apply_action",
        "record_intent",
        "advance_intent",
        "query_intent",
        "list_active_intents",
    }
    assert action.issubset(set(TOOL_REGISTRY))
    assert len(TOOL_REGISTRY) >= 19


def test_drift_propose_pr_in_registry():
    assert "ontology_drift_propose_pr" in TOOL_REGISTRY
    assert len(TOOL_REGISTRY) == 20


def test_registry_entries_are_callable():
    for name, fn in TOOL_REGISTRY.items():
        assert callable(fn), f"{name} not callable"


def test_bootstrap_init_returns_dict(tmp_path):
    template = (
        "/Users/haolin.dai/Documents/agent-readiness_project/"
        "agent-readiness-manifest/exemplar/ontology"
    )
    # Call the underlying library directly with manifest_template; the MCP
    # wrapper uses the default template path, which may differ between hosts.
    from agent_readiness.ontology.bootstrap import init_ontology
    from pathlib import Path
    report = init_ontology(tmp_path, profile="workspace", manifest_template=Path(template))
    assert report.files_written > 0
