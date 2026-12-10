from pydantic import ValidationError

from ..types import InvalidOutputError, T, Usage


class FakeProvider:
    """Provedor falso para testes: devolve respostas pré-definidas, em ordem.
    Cada item é um dict (saída do modelo) ou uma exceção (falha simulada)."""

    name = "fake"

    def __init__(self, responses: list, usage: Usage | None = None):
        self.responses = list(responses)
        self.usage = usage or Usage(100, 20)
        self.calls = 0

    def structured(self, *, model: str, system: str, user: str, schema: type[T],
                   max_tokens: int, timeout: float) -> tuple[T, Usage]:
        self.calls += 1
        item = self.responses.pop(0)
        if isinstance(item, Exception):
            raise item
        try:
            return schema.model_validate(item), self.usage
        except ValidationError as e:
            raise InvalidOutputError(str(e)) from e
