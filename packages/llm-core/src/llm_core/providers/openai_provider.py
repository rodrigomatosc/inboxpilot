import openai
from pydantic import ValidationError

from ..types import InvalidOutputError, RetryableError, T, Usage

_RETRYABLE = (openai.RateLimitError, openai.APITimeoutError,
              openai.APIConnectionError, openai.InternalServerError)


class OpenAIProvider:
    """Structured output via the Responses API: the SDK converts the Pydantic model to
    JSON schema and returns the already validated object in `output_parsed`."""

    name = "openai"

    def __init__(self, client: openai.OpenAI | None = None):
        self.client = client or openai.OpenAI()

    def structured(self, *, model: str, system: str, user: str, schema: type[T],
                   max_tokens: int, timeout: float) -> tuple[T, Usage]:
        try:
            resp = self.client.responses.parse(
                model=model, instructions=system, input=user,
                text_format=schema, max_output_tokens=max_tokens, timeout=timeout,
            )
        except _RETRYABLE as e:
            raise RetryableError(str(e)) from e
        except ValidationError as e:
            raise InvalidOutputError(str(e)) from e

        if resp.output_parsed is None:
            raise InvalidOutputError("The response was empty or refused.")
        return resp.output_parsed, Usage(resp.usage.input_tokens, resp.usage.output_tokens)
