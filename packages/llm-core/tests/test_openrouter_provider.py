from types import SimpleNamespace

import httpx
import openai
import pytest
from llm_core import InvalidOutputError, RetryableError, Usage
from llm_core.providers.openrouter_provider import OpenRouterProvider
from pydantic import BaseModel


class Triage(BaseModel):
    category: str
    needs_reply: bool


def make_provider(result):
    """SDK stub: parse returns `result` (or raises it, if an exception) and records the kwargs."""
    calls = []

    def parse(**kwargs):
        calls.append(kwargs)
        if isinstance(result, Exception):
            raise result
        return result

    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(parse=parse)))
    return OpenRouterProvider(client), calls


def response(parsed):
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(parsed=parsed))],
        usage=SimpleNamespace(prompt_tokens=10, completion_tokens=3),
    )


def call(provider):
    return provider.structured(model="vendor/m", system="s", user="u", schema=Triage,
                               max_tokens=100, timeout=5.0)


def test_returns_parsed_and_usage():
    triage = Triage(category="request", needs_reply=True)
    provider, calls = make_provider(response(triage))
    assert call(provider) == (triage, Usage(10, 3))
    assert calls[0]["extra_body"] == {"provider": {"require_parameters": True}}
    assert calls[0]["response_format"] is Triage


def test_empty_parsed_is_invalid_output():
    provider, _ = make_provider(response(None))
    with pytest.raises(InvalidOutputError):
        call(provider)


def test_rate_limit_is_retryable():
    req = httpx.Request("POST", "https://openrouter.ai/api/v1/chat/completions")
    err = openai.RateLimitError("429", response=httpx.Response(429, request=req), body=None)
    provider, _ = make_provider(err)
    with pytest.raises(RetryableError):
        call(provider)
