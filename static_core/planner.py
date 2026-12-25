"""A deterministic, non-executing intent planner for Phase 1.

The planner labels requests only. It never invokes tools, accesses files, or executes commands.
"""


def classify_intent(message: str) -> str:
    text = message.casefold().strip()
    if any(term in text for term in ("remember this", "save this", "don't forget")):
        return "memory_request_not_enabled"
    if any(term in text for term in ("open my files", "read my folder", "search my pc")):
        return "local_file_request_not_enabled"
    if any(term in text for term in ("search the web", "look this up online", "latest news")):
        return "web_research_request_not_enabled"
    if any(term in text for term in ("click", "type for me", "run this command", "control my pc")):
        return "desktop_action_requires_future_approval"
    return "conversation"
