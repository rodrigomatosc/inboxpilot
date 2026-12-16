"""Quick check against real providers. Usage:
    uv run --env-file .env python packages/llm-core/scripts/smoke.py anthropic:<model>
"""
import os
import sys

from llm_core import LLMClient
from llm_core.providers.anthropic_provider import AnthropicProvider
from llm_core.providers.openai_provider import OpenAIProvider
from llm_core.providers.openrouter_provider import OpenRouterProvider
from pydantic import BaseModel, Field

# USD per 1M tokens (input, output). Copy from the official pricing pages.
PRICES: dict[str, tuple[float, float]] = {
    # "anthropic:<model>": (0.0, 0.0),
    # "openai:<model>": (0.0, 0.0),
    # "openrouter:<vendor>/<model>": (0.0, 0.0),
}


class Triage(BaseModel):
    category: str = Field(description="request, meeting, informational, personal or newsletter")
    needs_reply: bool
    summary: str = Field(description="One-sentence summary")


EMAIL = """From: john.arnold@enron.com
Subject: Q3 numbers
Vince, can you send me the updated Q3 volatility numbers by Friday? Need them for the board deck."""

model = sys.argv[1]
providers = {"anthropic": AnthropicProvider(), "openai": OpenAIProvider()}
if os.environ.get("OPENROUTER_API_KEY"):
    providers["openrouter"] = OpenRouterProvider()
client = LLMClient(providers, PRICES)
r = client.structured(model=model, system="You triage corporate emails.",
                      user=EMAIL, schema=Triage)
print(r.data.model_dump_json(indent=2))
print(f"{r.model} | {r.usage.input_tokens} in / {r.usage.output_tokens} out | "
      f"US$ {r.cost_usd:.6f} | {r.latency_ms} ms")
