import os

import openai
from pydantic import ValidationError

from ..types import InvalidOutputError, RetryableError, T, Usage
from .openai_provider import _RETRYABLE  # mesmo SDK, mesmos erros


class OpenRouterProvider:
    """Saída estruturada via Chat Completions (API compatível com OpenAI).
    require_parameters faz o OpenRouter só rotear para hosts que suportam response_format."""

    name = "openrouter"

    def __init__(self, client: openai.OpenAI | None = None):
        # os.environ[...] falha alto: sem isso o SDK usaria OPENAI_API_KEY em silêncio.
        self.client = client or openai.OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.environ["OPENROUTER_API_KEY"],
        )

    def structured(self, *, model: str, system: str, user: str, schema: type[T],
                   max_tokens: int, timeout: float) -> tuple[T, Usage]:
        try:
            resp = self.client.chat.completions.parse(
                model=model, max_tokens=max_tokens, timeout=timeout,
                messages=[{"role": "system", "content": system},
                          {"role": "user", "content": user}],
                response_format=schema,
                extra_body={"provider": {"require_parameters": True}},
            )
        except _RETRYABLE as e:
            raise RetryableError(str(e)) from e
        except (ValidationError, openai.LengthFinishReasonError) as e:
            raise InvalidOutputError(str(e)) from e

        parsed = resp.choices[0].message.parsed
        if parsed is None:
            raise InvalidOutputError("A resposta veio vazia ou foi recusada.")
        return parsed, Usage(resp.usage.prompt_tokens, resp.usage.completion_tokens)
