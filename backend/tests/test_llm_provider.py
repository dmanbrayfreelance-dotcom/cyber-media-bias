import pytest

from backend.app.services.llm_classifier import (
    LLMClassifier,
    LLMConfigurationError,
    resolve_hybrid_classification,
)


def test_llm_provider_is_disabled_without_explicit_configuration(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("ENABLE_LLM_CLASSIFICATION", "false")
    monkeypatch.setenv("ENABLE_LOCAL_LLM", "false")
    provider = LLMClassifier()
    assert provider.status()["enabled"] is False


@pytest.mark.asyncio
async def test_disabled_llm_provider_never_fakes_inference(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("ENABLE_LLM_CLASSIFICATION", "false")
    monkeypatch.setenv("ENABLE_LOCAL_LLM", "false")
    provider = LLMClassifier()
    with pytest.raises(LLMConfigurationError):
        await provider.classify("A cybersecurity article")


@pytest.mark.asyncio
async def test_local_qwen_generative_llm_inference_on_unseen_text(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("ENABLE_LLM_CLASSIFICATION", "false")
    monkeypatch.setenv("ENABLE_LOCAL_LLM", "true")
    provider = LLMClassifier()
    assert provider.status()["enabled"] is True
    assert provider.active_provider == "local_qwen_instruct"

    res = await provider.classify(
        "LockBit ransomware gang encrypted patient records at a German hospital in Berlin, demanding $2 million ransom."
    )
    assert res["provider"] == "local_qwen_instruct"
    assert res["cybersecurity_relevant"] is True
    assert res["attack_type"] in {"Ransomware", "Malware", "Data Breach"}
    assert 0 <= res["event_significance"] <= 5
    assert 0.0 <= res["confidence"] <= 1.0


def test_hybrid_classification_never_hides_ml_fallback_provenance():
    low_conf_llm = {
        "attack_type": "Unspecified",
        "affected_industry": "Other / Unspecified",
        "confidence": 0.42,
    }
    ml_att = {"predicted_attack_type": "Zero-Day", "confidence": 0.81}
    ml_ind = {"predicted_industry": "Technology & Software", "confidence": 0.76}

    hybrid = resolve_hybrid_classification(low_conf_llm, ml_att, ml_ind)
    assert hybrid["attack_type"] == "Zero-Day"
    assert hybrid["llm_attack_type"] == "Unspecified"
    assert hybrid["ml_attack_type"] == "Zero-Day"
    assert hybrid["attack_type_source"] == "ml_fallback_llm_unspecified"
    assert hybrid["affected_industry"] == "Technology & Software"
    assert hybrid["affected_industry_source"] == "ml_fallback_llm_unspecified"
    assert "ML=Zero-Day" in hybrid["hybrid_disclosure"]
