from __future__ import annotations

from dataclasses import dataclass

from langfuse import get_client
from openinference.instrumentation.openai_agents import OpenAIAgentsInstrumentor


@dataclass
class Telemetry:
    client: object

    @classmethod
    def initialize(cls) -> "Telemetry":
        # The Langfuse SDK installs its OTel span processor from environment
        # credentials. Instrumentation must be active before any agent run.
        # exclusive_processor=True (the instrumentation default) replaces the
        # Agents SDK's native OpenAI exporter, so traces go only to Langfuse.
        OpenAIAgentsInstrumentor().instrument(exclusive_processor=True)
        return cls(client=get_client())

    def auth_check(self) -> bool:
        return bool(self.client.auth_check())

    def flush(self) -> None:
        self.client.flush()

    def shutdown(self) -> None:
        shutdown = getattr(self.client, "shutdown", None)
        if shutdown is not None:
            shutdown()
        else:
            self.flush()
