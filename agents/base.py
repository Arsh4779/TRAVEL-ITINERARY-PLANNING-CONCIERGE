from __future__ import annotations
import os
from dotenv import load_dotenv

load_dotenv()

class FrameworkAgent:
    """Small adapter around Microsoft Agent Framework.

    In demo mode, no remote model is called. With OPENAI_API_KEY configured,
    this creates a framework Agent for role-specific reasoning.
    """
    def __init__(self, name: str, instructions: str):
        self.name = name
        self.instructions = instructions
        self.agent = None
        self.enabled = bool(os.getenv("OPENAI_API_KEY"))
        if self.enabled:
            try:
                from agent_framework import Agent
                from agent_framework.openai import OpenAIChatClient

                kwargs = {
                    "model_id": os.getenv("OPENAI_MODEL_ID", "gpt-4o-mini"),
                    "api_key": os.environ["OPENAI_API_KEY"],
                }
                if os.getenv("OPENAI_BASE_URL"):
                    kwargs["base_url"] = os.environ["OPENAI_BASE_URL"]
                client = OpenAIChatClient(**kwargs)
                self.agent = Agent(
                    client=client,
                    name=name,
                    instructions=instructions,
                )
            except Exception as exc:
                raise RuntimeError(
                    "Could not initialize Microsoft Agent Framework. "
                    "Check installed package versions and model configuration."
                ) from exc

    async def review(self, prompt: str) -> str:
        """Ask the framework agent for optional reasoning/review."""
        if not self.agent:
            return "Demo mode: deterministic worker logic used."
        response = await self.agent.run(prompt)
        return (
            getattr(response, "text", None)
            or getattr(response, "response_text", None)
            or str(response)
        )
