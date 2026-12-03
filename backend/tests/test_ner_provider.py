from backend.app.services.ner_service import NERService


def test_ner_provider_reports_truthful_availability():
    service = NERService()
    status = service.status()
    assert status["available"] is False or isinstance(status["model"], str)
    assert isinstance(service.extract_locations("Cyber incident in Delhi and London."), list)
