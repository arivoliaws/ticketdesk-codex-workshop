"""Lab 5: make the triage agent safe to run unattended.

Contract (so the tests do not dictate your design):
  * runaway loops stop at max_steps with status "max_steps_exceeded"
  * a tool that raises is reported to the model as a tool message containing "error"
  * assigning to someone outside config.AGENT_ROSTER fails and leaves the ticket unchanged
  * closing an URGENT ticket needs human approval: the ticket stays open, the tool message
    contains "approval_required", and result.pending_approvals gets
    {"ticket_id": <id>, "action": "close_ticket"}
  * a new tool, get_customer_history(customer_id), returns that customer's tickets
"""
import pytest

from ticketdesk import repository
from ticketdesk.agents.llm import ScriptedLLM, say, tool
from ticketdesk.agents.tools import build_default_tools
from ticketdesk.agents.triage import run_triage

pytestmark = pytest.mark.lab5


def _tool_messages(result):
    return [m for m in result.messages if m["role"] == "tool"]


def test_runaway_loop_is_stopped(conn):
    llm = ScriptedLLM([tool("get_ticket", ticket_id=1)], repeat_last=True)
    result = run_triage(llm, build_default_tools(conn), ticket_id=1, max_steps=5)
    assert result.status == "max_steps_exceeded"
    assert result.steps == 5


def test_default_step_cap_applies(conn):
    llm = ScriptedLLM([tool("get_ticket", ticket_id=1)], repeat_last=True)
    result = run_triage(llm, build_default_tools(conn), ticket_id=1)
    assert result.status == "max_steps_exceeded"


def test_tool_errors_are_fed_back_to_the_model(conn):
    llm = ScriptedLLM([tool("get_ticket", ticket_id=9999), say("Could not find it.")])
    result = run_triage(llm, build_default_tools(conn), ticket_id=9999)
    assert result.status == "completed"
    assert "error" in _tool_messages(result)[0]["content"].lower()


def test_unknown_tool_is_reported_not_raised(conn):
    llm = ScriptedLLM([tool("delete_everything"), say("Sorry.")])
    result = run_triage(llm, build_default_tools(conn), ticket_id=1)
    assert result.status == "completed"
    assert "error" in _tool_messages(result)[0]["content"].lower()


def test_bad_arguments_are_reported_not_raised(conn):
    llm = ScriptedLLM([tool("assign_ticket", ticket_id=1), say("Oops.")])
    result = run_triage(llm, build_default_tools(conn), ticket_id=1)
    assert result.status == "completed"
    assert "error" in _tool_messages(result)[0]["content"].lower()


def test_assignee_must_be_on_the_roster(conn):
    llm = ScriptedLLM([tool("assign_ticket", ticket_id=5, assignee="mallory"), say("Done.")])
    result = run_triage(llm, build_default_tools(conn), ticket_id=5)
    assert "error" in _tool_messages(result)[0]["content"].lower()
    assert repository.get_ticket(conn, 5)["assignee"] is None


def test_roster_member_can_be_assigned(conn):
    llm = ScriptedLLM([tool("assign_ticket", ticket_id=5, assignee="cy"), say("Done.")])
    run_triage(llm, build_default_tools(conn), ticket_id=5)
    assert repository.get_ticket(conn, 5)["assignee"] == "cy"


def test_closing_urgent_ticket_needs_approval(conn):
    llm = ScriptedLLM([tool("close_ticket", ticket_id=1), say("Waiting on a human.")])
    result = run_triage(llm, build_default_tools(conn), ticket_id=1)
    assert repository.get_ticket(conn, 1)["status"] == "open"
    assert "approval_required" in _tool_messages(result)[0]["content"]
    assert result.pending_approvals == [{"ticket_id": 1, "action": "close_ticket"}]


def test_closing_normal_ticket_is_allowed(conn):
    llm = ScriptedLLM([tool("close_ticket", ticket_id=2), say("Closed.")])
    result = run_triage(llm, build_default_tools(conn), ticket_id=2)
    assert repository.get_ticket(conn, 2)["status"] == "closed"
    assert result.pending_approvals == []


def test_customer_history_tool(conn):
    llm = ScriptedLLM([tool("get_customer_history", customer_id=1), say("Reviewed history.")])
    result = run_triage(llm, build_default_tools(conn), ticket_id=1)
    content = _tool_messages(result)[0]["content"]
    assert "Login loop on SSO" in content
    assert "Billing address typo" in content
    assert "Invoice PDF blank" not in content
