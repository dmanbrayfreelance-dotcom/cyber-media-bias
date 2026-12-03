import math
import re
from pathlib import Path

import httpx
import pytest
from fastapi import HTTPException

from backend.app.models.schemas import LiveAnalysisRequest
from backend.app.routes.analyze import analyze_content
from backend.app.services.ingestion import (
    IngestionError,
    IngestionService,
    UnsafeURLError,
)
from backend.app.services.stats_engine import StatsEngine


def test_no_tracked_credentials_in_active_config():
    repo_root = Path(__file__).resolve().parents[2]
    targets = [
        repo_root / "backend" / "app" / "config.py",
        repo_root / "backend" / "app" / "db" / "mongo.py",
        repo_root / "docker-compose.yml",
        repo_root / ".env.example",
        repo_root / "render.yaml",
    ]
    for path in targets:
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"mongodb(?:\+srv)?://[^<\s]+:[^@\s]+@", text), f"Exposed credential in {path}"
        assert "tlsAllowInvalidCertificates" not in text, f"Insecure TLS flag in {path}"
        assert not re.search(r"\bsk-[A-Za-z0-9]{20,}", text), f"API key pattern in {path}"


@pytest.mark.asyncio
async def test_ssrf_url_validation_blocks_prohibited_destinations():
    blocked_urls = [
        "",
        "file:///etc/passwd",
        "ftp://example.com/data",
        "http://localhost:8000/api/health",
        "http://service.internal/admin",
        "http://127.0.0.1:8080/",
        "http://169.254.169.254/latest/meta-data/",
        "http://[::1]/",
        "http://[::ffff:127.0.0.1]/",
        "http://user:pass@example.com/article",
        "https://example.com/" + ("a" * 2100),
    ]
    for bad in blocked_urls:
        with pytest.raises(UnsafeURLError):
            await IngestionService._validate_public_url(bad)


@pytest.mark.asyncio
async def test_fetch_bytes_blocks_redirect_to_private_ip_and_bad_responses(monkeypatch):
    class FakeResponse:
        def __init__(self, status_code, headers=None, chunks=None):
            self.status_code = status_code
            self.headers = headers or {}
            self._chunks = chunks or []

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def aiter_bytes(self):
            for c in self._chunks:
                yield c

    class FakeAsyncClient:
        def __init__(self, responses):
            self._responses = responses

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        def stream(self, method, url, headers=None):
            return self._responses.pop(0)

    async def fake_validate(cls, url):
        if "127.0.0.1" in url or "localhost" in url:
            raise UnsafeURLError("Private address blocked")
        return url

    monkeypatch.setattr(IngestionService, "_validate_public_url", classmethod(fake_validate))

    # 1. Redirect into loopback must raise UnsafeURLError
    monkeypatch.setattr(
        httpx,
        "AsyncClient",
        lambda **kw: FakeAsyncClient([FakeResponse(302, {"location": "http://127.0.0.1/secret"})]),
    )
    with pytest.raises(UnsafeURLError):
        await IngestionService._fetch_bytes("https://example.com/start", IngestionService.HTML_CONTENT_TYPES)

    # 2. Disallowed MIME type must raise IngestionError
    monkeypatch.setattr(
        httpx,
        "AsyncClient",
        lambda **kw: FakeAsyncClient([FakeResponse(200, {"content-type": "application/octet-stream"}, [b"abc"])]),
    )
    with pytest.raises(IngestionError):
        await IngestionService._fetch_bytes("https://example.com/bin", IngestionService.HTML_CONTENT_TYPES)

    # 3. Oversized payload must raise IngestionError
    monkeypatch.setattr(
        httpx,
        "AsyncClient",
        lambda **kw: FakeAsyncClient([
            FakeResponse(200, {"content-type": "text/html"}, [b"x" * (IngestionService.MAX_RESPONSE_BYTES + 1)])
        ]),
    )
    with pytest.raises(IngestionError):
        await IngestionService._fetch_bytes("https://example.com/big", IngestionService.HTML_CONTENT_TYPES)


@pytest.mark.asyncio
async def test_analyze_url_failure_never_returns_fabricated_scorecard():
    req = LiveAnalysisRequest(input_type="url", content="http://169.254.169.254/latest/meta-data/")
    with pytest.raises(HTTPException) as exc_info:
        await analyze_content(req)
    assert exc_info.value.status_code == 422


def test_bayesian_and_numerical_stability_edge_cases():
    # Empty corpus
    empty_bayes = StatsEngine.compute_bayesian_posteriors([])
    assert empty_bayes["sample_size"] == 0
    assert math.isclose(sum(empty_bayes["prior_distribution"].values()), 1.0, rel_tol=1e-9, abs_tol=1e-9)

    # Zero-sum custom priors must safely fall back to uniform normalized priors
    articles = [{"source": "S1", "attack_type": "Ransomware", "significance_score": 4}]
    zero_custom = StatsEngine.compute_bayesian_posteriors(
        articles, prior_mode="custom", custom_priors={"Ransomware": 0.0}
    )
    assert math.isclose(sum(zero_custom["prior_distribution"].values()), 1.0, rel_tol=1e-9, abs_tol=1e-9)
    for post in zero_custom["source_conditional_posteriors"].values():
        assert math.isclose(sum(post.values()), 1.0, rel_tol=1e-9, abs_tol=1e-9)

    # Entropy & KL edge cases
    assert StatsEngine.calculate_shannon_entropy({}) == (0.0, 0.0)
    assert StatsEngine.calculate_shannon_entropy({"A": 0, "B": 0}) == (0.0, 0.0)
    assert StatsEngine.calculate_kl_divergence({}, {}) == (0.0, 0.0)
    kl_disjoint, jsd_disjoint = StatsEngine.calculate_kl_divergence({"A": 10}, {"B": 10})
    assert math.isfinite(kl_disjoint) and kl_disjoint > 0
    assert 0.0 <= jsd_disjoint <= 1.0
