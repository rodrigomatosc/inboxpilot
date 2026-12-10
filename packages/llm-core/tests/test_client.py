import pytest
from llm_core import InvalidOutputError, LLMClient, RetryableError, Usage
from llm_core.providers import FakeProvider
from pydantic import BaseModel


class Triage(BaseModel):
    category: str
    needs_reply: bool


PRICES = {"fake:m1": (1.0, 5.0)}  # USD por 1M de tokens (só para teste)


def make_client(responses):
    fake = FakeProvider(responses, usage=Usage(1_000, 200))
    return LLMClient({"fake": fake}, PRICES), fake


def test_returns_validated_object_and_cost():
    client, _ = make_client([{"category": "pedido", "needs_reply": True}])
    result = client.structured(model="fake:m1", system="s", user="u", schema=Triage)
    assert result.data == Triage(category="pedido", needs_reply=True)
    assert result.usage.input_tokens == 1_000
    # 1000 * 1.0/1M + 200 * 5.0/1M = 0.002
    assert result.cost_usd == pytest.approx(0.002)


def test_invalid_output_is_not_silently_accepted():
    client, _ = make_client([{"category": "pedido"}])  # falta needs_reply
    with pytest.raises(InvalidOutputError):
        client.structured(model="fake:m1", system="s", user="u", schema=Triage)


def test_missing_price_fails_loudly():
    fake = FakeProvider([{"category": "x", "needs_reply": False}])
    client = LLMClient({"fake": fake}, prices={})
    with pytest.raises(ValueError, match="Preço não configurado"):
        client.structured(model="fake:m1", system="s", user="u", schema=Triage)


def test_provider_errors_propagate_for_now():
    # Na segunda-feira isto vira retry + fallback.
    client, _ = make_client([RetryableError("429")])
    with pytest.raises(RetryableError):
        client.structured(model="fake:m1", system="s", user="u", schema=Triage)
