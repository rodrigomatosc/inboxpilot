import anthropic
from pydantic import ValidationError

from ..types import InvalidOutputError, RetryableError, T, Usage

_RETRYABLE = (anthropic.RateLimitError, anthropic.APITimeoutError,
              anthropic.APIConnectionError, anthropic.InternalServerError)


class AnthropicProvider:
    """Saída estruturada via tool use: o modelo é obrigado a 'chamar' uma ferramenta
    cujo input_schema é o JSON schema do modelo Pydantic."""

    name = "anthropic"

    def __init__(self, client: anthropic.Anthropic | None = None):
        self.client = client or anthropic.Anthropic()

    def structured(self, *, model: str, system: str, user: str, schema: type[T],
                   max_tokens: int, timeout: float) -> tuple[T, Usage]:
        tool = {
            "name": "responder",
            "description": f"Devolve o resultado no formato {schema.__name__}.",
            "input_schema": schema.model_json_schema(),
        }
        try:
            resp = self.client.messages.create(
                model=model, system=system, max_tokens=max_tokens, timeout=timeout,
                messages=[{"role": "user", "content": user}],
                tools=[tool], tool_choice={"type": "tool", "name": "responder"},
            )
        except _RETRYABLE as e:
            raise RetryableError(str(e)) from e

        block = next((b for b in resp.content if b.type == "tool_use"), None)
        if block is None:
            raise InvalidOutputError("A resposta não trouxe a chamada da ferramenta.")
        try:
            data = schema.model_validate(block.input)
        except ValidationError as e:
            raise InvalidOutputError(str(e)) from e
        return data, Usage(resp.usage.input_tokens, resp.usage.output_tokens)
