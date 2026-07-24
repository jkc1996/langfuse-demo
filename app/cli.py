from __future__ import annotations

import asyncio
import os
import sys
import uuid

from agents import SQLiteSession

from app.agent import build_agent, run_turn
from app.config import Settings
from app.telemetry import Telemetry


async def run_cli() -> int:
    try:
        settings = Settings.from_env()
    except ValueError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        print("Copy .env.example to .env and fill in the required values.", file=sys.stderr)
        return 2

    os.environ["OPENAI_API_KEY"] = settings.openai_api_key

    telemetry = Telemetry.initialize()
    try:
        if not telemetry.auth_check():
            print(
                "Langfuse authentication failed. Check LANGFUSE_BASE_URL and "
                "the project keys in .env.",
                file=sys.stderr,
            )
            return 3

        session_id = f"cli-{uuid.uuid4().hex[:12]}"
        session = SQLiteSession(session_id)
        agent = build_agent(settings)

        print("Local support agent")
        print(f"Model: {settings.openai_model}")
        print(f"Langfuse: {settings.langfuse_base_url}")
        print(f"Session: {session_id}")
        print("Type 'exit' or 'quit' to stop.\n")

        while True:
            try:
                prompt = (await asyncio.to_thread(input, "You> ")).strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if not prompt:
                continue
            if prompt.lower() in {"exit", "quit"}:
                break

            try:
                answer = await run_turn(agent, prompt, session, session_id)
                print(f"Agent> {answer}\n")
            except Exception as exc:
                # Avoid printing request bodies or secrets while still making the
                # failure visible in the observed support-turn.
                print(f"Agent run failed: {type(exc).__name__}: {exc}\n", file=sys.stderr)
            finally:
                telemetry.flush()
        return 0
    finally:
        telemetry.shutdown()


def main() -> None:
    raise SystemExit(asyncio.run(run_cli()))
