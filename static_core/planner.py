"""Deterministic, non-executing intent labels; permissions remain application-owned."""


def classify_intent(message: str) -> str:
    text = message.casefold().strip()
    if any(term in text for term in ("remember this", "save this", "don't forget")):
        return "memory_save_requires_explicit_user_action"
    if any(term in text for term in ("open my files", "read my folder", "search my pc")):
        return "file_search_requires_user_action"
    if any(term in text for term in ("search the web", "look this up online", "latest news")):
        return "web_research_not_enabled"
    if any(term in text for term in ("click", "type for me", "run this command", "control my pc")):
        return "desktop_action_requires_future_approval"
    return "conversation"
