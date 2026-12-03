from backend.app.services.ner_service import NERService


def test_ner_provider_reports_truthful_availability():
    service = NERService()
    status = service.status()
    assert status["available"] is True
    assert status["provider"] in {"transformers_wikineural", "spacy"}


def test_multilingual_ner_and_incidental_disambiguation():
    service = NERService()

    reg_en, country_en, ents_en, _ = service.resolve_incident_geography(
        "Correspondent in London reported that hackers attacked power substations in Ukraine."
    )
    assert reg_en == "Europe"
    assert country_en == "Ukraine"
    london_roles = [e["role"] for e in ents_en if e["text"] == "London"]
    assert london_roles == ["incidental_mention"]

    reg_de, _, _, _ = service.resolve_incident_geography(
        "Schwerer Ransomware-Angriff legt Krankenhausnetzwerk in Berlin lahm."
    )
    assert reg_de == "Europe"

    reg_es, _, _, _ = service.resolve_incident_geography(
        "Ataque cibernético en Madrid afecta a sistemas financieros en España."
    )
    assert reg_es == "Europe"

    reg_ru, _, _, _ = service.resolve_incident_geography(
        "Хакеры атаковали энергосети в Киеве и Украине."
    )
    assert reg_ru == "Europe"

    reg_none, _, ents_none, _ = service.resolve_incident_geography(
        "A critical zero-day vulnerability CVE-2024-9999 affects kernel drivers."
    )
    assert reg_none == "Unknown"
    assert ents_none == []
