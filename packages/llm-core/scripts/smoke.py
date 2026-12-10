"""Teste rápido com provedores reais. Uso:
    uv run --env-file .env python packages/llm-core/scripts/smoke.py anthropic:<modelo>
"""
import os
import sys

from llm_core import LLMClient
from llm_core.providers.anthropic_provider import AnthropicProvider
from llm_core.providers.openai_provider import OpenAIProvider
from llm_core.providers.openrouter_provider import OpenRouterProvider
from pydantic import BaseModel, Field

# USD por 1M de tokens (entrada, saída). Copie das páginas oficiais de preço.
PRICES: dict[str, tuple[float, float]] = {
    # "anthropic:<modelo>": (0.0, 0.0),
    # "openai:<modelo>": (0.0, 0.0),
    # "openrouter:<vendor>/<modelo>": (0.0, 0.0),
}


class Triage(BaseModel):
    category: str = Field(description="pedido, reuniao, informativo, pessoal ou newsletter")
    needs_reply: bool
    summary: str = Field(description="Resumo em uma frase")


EMAIL = """From: john.arnold@enron.com
Subject: Q3 numbers
Vince, can you send me the updated Q3 volatility numbers by Friday? Need them for the board deck."""

model = sys.argv[1]
providers = {"anthropic": AnthropicProvider(), "openai": OpenAIProvider()}
if os.environ.get("OPENROUTER_API_KEY"):
    providers["openrouter"] = OpenRouterProvider()
client = LLMClient(providers, PRICES)
r = client.structured(model=model, system="Você faz triagem de e-mails corporativos.",
                      user=EMAIL, schema=Triage)
print(r.data.model_dump_json(indent=2))
print(f"{r.model} | {r.usage.input_tokens} in / {r.usage.output_tokens} out | "
      f"US$ {r.cost_usd:.6f} | {r.latency_ms} ms")
