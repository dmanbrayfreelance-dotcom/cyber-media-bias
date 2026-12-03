import pytest

from backend.app.services.llm_classifier import LLMClassifier, LLMConfigurationError


def test_llm_provider_is_disabled_without_explicit_configuration(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("ENABLE_LLM_CLASSIFICATION", "false")
    provider = LLMClassifier()
    assert provider.status()["enabled"] is False


@pytest.mark.asyncio
async def test_disabled_llm_provider_never_fakes_inference(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("ENABLE_LLM_CLASSIFICATION", "false")
    provider = LLMClassifier()
    with pytest.raises(LLMConfigurationError):
        await provider.classify("A cybersecurity article")
