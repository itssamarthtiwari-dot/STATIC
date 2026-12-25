from static_core.planner import classify_intent


def test_regular_message_is_conversation():
    assert classify_intent("Explain how solar panels work") == "conversation"


def test_memory_is_not_enabled_in_phase_one():
    assert classify_intent("Remember this for later") == "memory_request_not_enabled"


def test_local_file_access_is_not_enabled():
    assert classify_intent("Search my PC for invoices") == "local_file_request_not_enabled"


def test_web_research_is_not_enabled():
    assert classify_intent("Search the web for current weather") == "web_research_request_not_enabled"


def test_desktop_actions_are_flagged_for_future_approval():
    assert classify_intent("Run this command for me") == "desktop_action_requires_future_approval"
