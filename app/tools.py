from __future__ import annotations

from typing import Literal

from agents import function_tool


KNOWLEDGE_BASE = {
    "password-reset": (
        "Use the sign-in page's 'Forgot password' link. The reset link expires "
        "after 30 minutes. Check spam before requesting another link."
    ),
    "billing": (
        "Invoices are under Settings > Billing > Invoices. Only workspace owners "
        "can change billing details or download organization invoices."
    ),
    "api-key": (
        "Create or revoke API keys under Settings > Developer > API keys. Treat "
        "keys as secrets and rotate any key that was exposed."
    ),
    "service-status": (
        "For this POC, service status is checked locally. A production support "
        "agent should call the organization's authoritative status service."
    ),
}


def lookup_article(topic: str) -> str:
    """Return the closest exact knowledge-base article."""
    normalized = topic.strip().lower().replace("_", "-").replace(" ", "-")
    if normalized == "simulate-error":
        raise RuntimeError("Intentional knowledge-base failure for trace testing")
    if normalized not in KNOWLEDGE_BASE:
        available = ", ".join(sorted(KNOWLEDGE_BASE))
        return f"No exact article for '{topic}'. Available topics: {available}."
    return KNOWLEDGE_BASE[normalized]


def calculate_priority(
    impact: Literal["one-user", "team", "all-users"],
    blocked: bool,
    security_related: bool = False,
) -> str:
    """Apply the deterministic POC ticket-priority policy."""
    if security_related or (impact == "all-users" and blocked):
        return "P0 - immediate incident response"
    if impact == "all-users" or (impact == "team" and blocked):
        return "P1 - respond within 1 hour"
    if blocked or impact == "team":
        return "P2 - respond within 1 business day"
    return "P3 - normal queue"


@function_tool
def search_support_knowledge(topic: str) -> str:
    """Look up a support article by topic.

    Valid topics include password-reset, billing, api-key, and service-status.
    Use simulate-error only when the user explicitly asks to test error tracing.
    """
    return lookup_article(topic)


@function_tool
def classify_ticket_priority(
    impact: Literal["one-user", "team", "all-users"],
    blocked: bool,
    security_related: bool = False,
) -> str:
    """Classify a support ticket using impact, blockage, and security risk."""
    return calculate_priority(impact, blocked, security_related)
