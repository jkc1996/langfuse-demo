from __future__ import annotations

from agents import Agent, Runner, SQLiteSession
from langfuse import get_client, observe, propagate_attributes

from app.config import Settings
from app.tools import classify_ticket_priority, search_support_knowledge


INSTRUCTIONS = """
You are a concise support-triage agent for a demonstration application.

Use the knowledge-base tool for product-support instructions. Use the priority
tool whenever the user describes impact, blockage, or a security concern.
If both information and prioritization are needed, call both tools. Clearly say
that answers come from a small demonstration knowledge base. Never invent an
article. Ask only for information needed to choose a valid priority.
""".strip()


def build_agent(settings: Settings) -> Agent:
    return Agent(
        name="Local support triage agent",
        instructions=INSTRUCTIONS,
        model=settings.openai_model,
        tools=[search_support_knowledge, classify_ticket_priority],
    )


@observe(name="support-turn", capture_input=False, capture_output=False)
async def run_turn(
    agent: Agent,
    prompt: str,
    session: SQLiteSession,
    session_id: str,
) -> str:
    langfuse = get_client()
    with propagate_attributes(
        session_id=session_id,
        user_id="local-poc-user",
        tags=["local-poc", "openai-agents"],
        metadata={"interface": "cli", "capture_mode": "full"},
        version="0.1.0",
    ):
        # Record only the business-level input/output on the parent span. The
        # Agent and SQLiteSession arguments are framework internals containing
        # large object graphs that are not useful in the Langfuse UI.
        langfuse.update_current_span(input={"prompt": prompt})
        result = await Runner.run(agent, prompt, session=session)
        output = str(result.final_output)
        langfuse.update_current_span(output={"answer": output})
        return output
