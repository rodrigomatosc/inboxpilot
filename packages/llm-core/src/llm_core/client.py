import time

from .pricing import Prices, cost_usd
from .providers.base import Provider
from .types import LLMResult, T


class LLMClient:
    """Ponto único de acesso a LLMs. Os projetos só conversam com esta classe."""

    def __init__(self, providers: dict[str, Provider], prices: Prices):
        self.providers = providers
        self.prices = prices

    def structured(self, *, model: str, system: str, user: str, schema: type[T],
                   max_tokens: int = 1024, timeout: float = 30.0) -> LLMResult[T]:
        provider_name, model_name = model.split(":", 1)
        provider = self.providers[provider_name]

        start = time.perf_counter()
        data, usage = provider.structured(
            model=model_name, system=system, user=user, schema=schema,
            max_tokens=max_tokens, timeout=timeout,
        )
        latency_ms = int((time.perf_counter() - start) * 1000)
        return LLMResult(
            data=data, model=model, usage=usage,
            cost_usd=cost_usd(model, usage, self.prices), latency_ms=latency_ms,
        )
