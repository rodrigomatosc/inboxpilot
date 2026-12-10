from typing import Protocol

from ..types import T, Usage


class Provider(Protocol):
    name: str

    def structured(
        self, *, model: str, system: str, user: str, schema: type[T],
        max_tokens: int, timeout: float,
    ) -> tuple[T, Usage]: ...
