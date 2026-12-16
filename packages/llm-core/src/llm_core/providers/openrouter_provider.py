import os

import openai
from pydantic import ValidationError

from ..types import InvalidOutputError, RetryableError, T, Usage
from .openai_provider import _RETRYABLE  # same SDK, same errors


class OpenRouterProvider:
    """Structured output via Chat Completions (OpenAI-compatible API).
    require_parameters makes OpenRouter route only to hosts that support response_format."""

    name = "openrouter"

    def __init__(self, client: openai.OpenAI | None = None):
        # os.environ[...] fails loudly: otherwise the SDK would silently use OPENAI_API_KEY.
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
            raise InvalidOutputError("The response was empty or refused.")
        return parsed, Usage(resp.usage.prompt_tokens, resp.usage.completion_tokens)
