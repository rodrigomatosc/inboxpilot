from dataclasses import dataclass
from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


@dataclass(frozen=True)
class Usage:
    input_tokens: int
    output_tokens: int


@dataclass(frozen=True)
class LLMResult(Generic[T]):
    data: T
    model: str  # "provedor:modelo"
    usage: Usage
    cost_usd: float
    latency_ms: int


class LLMError(Exception):
    """Erro base do llm-core."""


class RetryableError(LLMError):
    """Falha temporária do provedor (429, 5xx, timeout, rede). Vale tentar de novo."""


class InvalidOutputError(LLMError):
    """O modelo respondeu, mas a saída não passou na validação do schema."""
