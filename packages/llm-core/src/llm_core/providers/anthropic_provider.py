import anthropic
from pydantic import ValidationError

from ..types import InvalidOutputError, RetryableError, T, Usage

_TOOL_NAME = "respond"
_RETRYABLE = (anthropic.RateLimitError, anthropic.APITimeoutError,
              anthropic.APIConnectionError, anthropic.InternalServerError)


class AnthropicProvider:
    """Structured output via tool use: the model is forced to 'call' a tool
    whose input_schema is the Pydantic model's JSON schema."""

    name = "anthropic"

    def __init__(self, client: anthropic.Anthropic | None = None):
        self.client = client or anthropic.Anthropic()

    def structured(self, *, model: str, system: str, user: str, schema: type[T],
                   max_tokens: int, timeout: float) -> tuple[T, Usage]:
        tool = {
            "name": _TOOL_NAME,
            "description": f"Returns the result in the {schema.__name__} format.",
            "input_schema": schema.model_json_schema(),
        }
        try:
            resp = self.client.messages.create(
                model=model, system=system, max_tokens=max_tokens, timeout=timeout,
                messages=[{"role": "user", "content": user}],
                tools=[tool], tool_choice={"type": "tool", "name": _TOOL_NAME},
            )
        except _RETRYABLE as e:
            raise RetryableError(str(e)) from e

        block = next((b for b in resp.content if b.type == "tool_use"), None)
        if block is None:
            raise InvalidOutputError("The response did not include the tool call.")
        try:
            data = schema.model_validate(block.input)
        except ValidationError as e:
            raise InvalidOutputError(str(e)) from e
        return data, Usage(resp.usage.input_tokens, resp.usage.output_tokens)
