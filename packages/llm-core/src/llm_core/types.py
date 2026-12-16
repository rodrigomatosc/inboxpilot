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
    model: str  # "provider:model"
    usage: Usage
    cost_usd: float
    latency_ms: int


class LLMError(Exception):
    """Base error for llm-core."""


class RetryableError(LLMError):
    """Transient provider failure (429, 5xx, timeout, network). Worth retrying."""


class InvalidOutputError(LLMError):
    """The model responded, but the output failed schema validation."""
