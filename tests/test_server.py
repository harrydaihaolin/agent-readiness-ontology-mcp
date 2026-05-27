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
    # 20 tools through v0.1.0 + reason_over_ontology added in v0.2.0 = 21.
    assert len(TOOL_REGISTRY) == 21


def test_reason_over_ontology_in_registry():
    """Bundle C / v0.2.0 — thin wrapper around the engine's
    forward chainer. Asserted in the registry + smoke-called below
    so a CI miss surfaces immediately."""
    assert "reason_over_ontology" in TOOL_REGISTRY
    assert callable(TOOL_REGISTRY["reason_over_ontology"])


def test_reason_over_ontology_returns_envelope(tmp_path):
    """Empty workspace path — no ontology/ found, but the tool
    still returns a well-formed envelope with a warning."""
    from agent_readiness_ontology_mcp.server import reason_over_ontology

    result = reason_over_ontology(str(tmp_path))
    assert result["violations"] == []
    assert result["rule_filter"] is None
    assert "registered_rules" in result
    assert any(
        r.startswith("ontology.inference.") for r in result["registered_rules"]
    )
    assert "warning" in result


def test_reason_over_ontology_loads_real_ontology(tmp_path):
    """End-to-end: write a self-loop ontology, point the tool at
    it via the explicit ontology_root override, and confirm the
    violation surfaces in the envelope."""
    import yaml

    from agent_readiness_ontology_mcp.server import reason_over_ontology

    inst_dir = tmp_path / "ontology" / "instances" / "dependsOn"
    inst_dir.mkdir(parents=True)
    (inst_dir / "loop.yaml").write_text(
        yaml.safe_dump(
            {
                "apiVersion": "agent-readiness.io/v1",
                "kind": "LinkInstance",
                "metadata": {
                    "link_type": "dependsOn",
                    "id": "a--dependsOn--a",
                },
                "spec": {
                    "from": {"object_type": "Repo", "id": "a"},
                    "to": {"object_type": "Repo", "id": "a"},
                },
                "lifecycle": {
                    "state": "ratified",
                    "proposed_by": "test",
                    "proposed_at": "2026-05-26T00:00:00+00:00",
                    "confidence": 1.0,
                    "markers": [],
                    "ratified_by": "test",
                    "ratified_at": "2026-05-26T00:00:00+00:00",
                },
            },
            sort_keys=False,
        )
    )
    result = reason_over_ontology(
        str(tmp_path),
        rule_id="ontology.inference.irreflexive_dependsOn",
        ontology_root=str(tmp_path / "ontology"),
    )
    assert len(result["violations"]) == 1
    assert result["violations"][0]["rule_id"] == "ontology.inference.irreflexive_dependsOn"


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
