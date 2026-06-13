from letta.schemas.tool_rule import ContinueToolRule, RequiresApprovalToolRule
from letta.services.agent_manager import AgentManager


def _requires_approval_tool_names(tool_rules):
    return [rule.tool_name for rule in tool_rules if rule.type == "requires_approval"]


def test_memory_approval_rules_include_only_attached_memory_write_tools():
    tool_rules = [ContinueToolRule(tool_name="send_message")]

    updated_rules = AgentManager._add_requires_approval_tool_rules(
        tool_rules=tool_rules,
        requires_approval=set(),
        tool_names={"core_memory_append", "archival_memory_search", "conversation_search", "send_message"},
        require_approval_for_memory_edits=True,
    )

    assert updated_rules is tool_rules
    assert _requires_approval_tool_names(updated_rules) == ["core_memory_append"]


def test_memory_approval_rules_are_opt_in():
    updated_rules = AgentManager._add_requires_approval_tool_rules(
        tool_rules=[],
        requires_approval={"run_code"},
        tool_names={"core_memory_append", "run_code"},
        require_approval_for_memory_edits=False,
    )

    assert _requires_approval_tool_names(updated_rules) == ["run_code"]


def test_memory_approval_rules_dedupe_explicit_requires_approval():
    updated_rules = AgentManager._add_requires_approval_tool_rules(
        tool_rules=[RequiresApprovalToolRule(tool_name="core_memory_append")],
        requires_approval={"core_memory_append", "run_code"},
        tool_names={"core_memory_append", "run_code"},
        require_approval_for_memory_edits=True,
    )

    approval_tool_names = _requires_approval_tool_names(updated_rules)
    assert approval_tool_names.count("core_memory_append") == 1
    assert approval_tool_names == ["core_memory_append", "run_code"]
