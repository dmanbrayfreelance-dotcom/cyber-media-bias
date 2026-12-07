"""Social media (X/Reddit text & public RSS) cybersecurity narrative analysis service.

Honest scope disclosure: Live X/Twitter and Reddit authenticated developer APIs are not
configured. This service analyzes user-submitted posts or publicly accessible RSS feeds
(such as public subreddit .rss endpoints via SSRF-safe IngestionService) using the
same NLP, NER, significance, sentiment, and bias-comparison pipeline.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List

import numpy as np

from backend.app.services.extractor import ExtractorService
from backend.app.services.ml_classifier import ml_service
from backend.app.services.ner_service import ner_service
from backend.app.services.scoring_service import scoring_service


class SocialAnalysisService:
    @staticmethod
    def extract_social_metadata(text: str) -> Dict[str, Any]:
        hashtags = re.findall(r"#([A-Za-z0-9_]{2,40})", text or "")
        mentions = re.findall(r"@([A-Za-z0-9_]{2,40})", text or "")
        exclamations = (text or "").count("!")
        words = [w for w in (text or "").split() if w]
        caps_words = [w for w in words if len(w) > 3 and w.isupper() and w.isalpha()]
        caps_ratio = round(len(caps_words) / max(1, len(words)), 3)
        return {
            "hashtags": list(dict.fromkeys(hashtags))[:10],
            "mentions": list(dict.fromkeys(mentions))[:10],
            "exclamation_count": exclamations,
            "all_caps_ratio": caps_ratio,
        }

    @classmethod
    def analyze_posts(
        cls,
        posts: List[Dict[str, Any]],
        corpus_articles: List[Dict[str, Any]],
        source_mode: str = "user_submitted_posts",
    ) -> Dict[str, Any]:
        if not posts:
            return {
                "source_mode": source_mode,
                "api_disclosure": "Analyzes user-submitted social text or public RSS feeds; no authenticated X/Reddit API access.",
                "posts_analyzed": 0,
                "aggregate_metrics": {},
                "posts": [],
            }

        if not ml_service.is_trained and corpus_articles:
            ml_service.load_or_train(corpus_articles)
        if not scoring_service.is_sig_trained and corpus_articles:
            scoring_service.load_or_train_significance(corpus_articles)

        analyzed_items = []
        for idx, p in enumerate(posts):
            text = str(p.get("text") or "").strip()
            if len(text) < 5:
                continue
            platform = str(p.get("platform") or "X/Reddit").strip()
            author = str(p.get("author") or "anonymous").strip()

            social_meta = cls.extract_social_metadata(text)
            cves = ExtractorService.extract_cves(text)
            rule_ext = ExtractorService.analyze_full_text(text)

            ml_pred = ml_service.predict_attack_type(text) if ml_service.is_trained else {
                "predicted_attack_type": rule_ext["attack_type"],
                "confidence": rule_ext["attack_type_confidence"],
            }
            attack_type = ml_pred["predicted_attack_type"]
            scored = scoring_service.score_article(text, attack_type, rule_ext["affected_industry"])
            region, country, ner_ents, ner_provider = ner_service.resolve_incident_geography(text)
            if region == "Unknown":
                region = rule_ext["location"]
                country = rule_ext["country"]

            shap_attrs = ml_service.explain_prediction(text, attack_type) if ml_service.is_trained else []

            analyzed_items.append({
                "post_index": idx + 1,
                "platform": platform,
                "author": author,
                "text_snippet": text[:280],
                "attack_type": attack_type,
                "attack_confidence": ml_pred["confidence"],
                "affected_industry": rule_ext["affected_industry"],
                "location": region,
                "country": country,
                "ner_provider": ner_provider,
                "ner_locations": ner_ents[:5],
                "significance_score": scored["significance_score"],
                "sentiment_score": scored["sentiment_score"],
                "sentiment_label": scored["sentiment_label"],
                "framing": scored["framing"],
                "alarmist_score": scored["alarmist_score"],
                "technical_score": scored["technical_score"],
                "cve_ids": cves,
                "social_metadata": social_meta,
                "top_shap_features": shap_attrs[:5],
            })

        corpus_mean_alarm = round(float(np.mean([float(a.get("alarmist_score", 0.0)) for a in corpus_articles])), 2) if corpus_articles else 0.0
        corpus_mean_sig = round(float(np.mean([float(a.get("significance_score", 0)) for a in corpus_articles])), 2) if corpus_articles else 0.0

        social_mean_alarm = round(float(np.mean([x["alarmist_score"] for x in analyzed_items])), 2) if analyzed_items else 0.0
        social_mean_tech = round(float(np.mean([x["technical_score"] for x in analyzed_items])), 2) if analyzed_items else 0.0
        social_mean_sig = round(float(np.mean([x["significance_score"] for x in analyzed_items])), 2) if analyzed_items else 0.0
        social_mean_sent = round(float(np.mean([x["sentiment_score"] for x in analyzed_items])), 3) if analyzed_items else 0.0

        return {
            "source_mode": source_mode,
            "api_disclosure": (
                "Input mode: " + source_mode + ". Live integrations: "
                + ", ".join(f"{k} {v.replace('_', ' ')}" for k, v in integration_status().items()) + "."
            ),
            "indicator_disclaimer": INDICATOR_DISCLAIMER,
            "posts_analyzed": len(analyzed_items),
            "aggregate_metrics": {
                "mean_alarmist_score": social_mean_alarm,
                "mean_technical_score": social_mean_tech,
                "mean_significance_score": social_mean_sig,
                "mean_sentiment_score": social_mean_sent,
                "corpus_mean_alarmist_score": corpus_mean_alarm,
                "corpus_mean_significance_score": corpus_mean_sig,
                "alarmism_delta_vs_news_corpus": round(social_mean_alarm - corpus_mean_alarm, 2),
            },
            "posts": analyzed_items,
        }


INDICATOR_DISCLAIMER = (
    "Sentiment, alarmism (sensationalism) and narrative-skew scores are INDICATORS of framing. "
    "They are not verified misinformation detection: no fact-checking against ground truth is performed."
)


def integration_status() -> Dict[str, Any]:
    """Which live social integrations are configured (credentials only via environment)."""
    from backend.app.config import settings

    return {
        "reddit_oauth": "configured" if (settings.REDDIT_CLIENT_ID and settings.REDDIT_CLIENT_SECRET) else "not_configured",
        "x_api_v2": "configured" if settings.X_BEARER_TOKEN else "not_configured",
        "public_rss": "available",
        "user_submitted_posts": "available",
    }


async def fetch_reddit_posts(subreddit: str, limit: int = 10) -> List[Dict[str, Any]]:
    """Reddit official API, app-only OAuth (client_credentials). Requires REDDIT_CLIENT_ID/SECRET."""
    import re

    import httpx

    from backend.app.config import settings

    if not (settings.REDDIT_CLIENT_ID and settings.REDDIT_CLIENT_SECRET):
        raise RuntimeError("Reddit integration is not configured (set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET).")
    if not re.fullmatch(r"[A-Za-z0-9_]{2,21}", subreddit):
        raise ValueError("Invalid subreddit name.")
    headers = {"User-Agent": settings.REDDIT_USER_AGENT}
    async with httpx.AsyncClient(timeout=10.0, follow_redirects=False) as client:
        tok = await client.post(
            "https://www.reddit.com/api/v1/access_token",
            data={"grant_type": "client_credentials"},
            auth=(settings.REDDIT_CLIENT_ID, settings.REDDIT_CLIENT_SECRET),
            headers=headers,
        )
        tok.raise_for_status()
        headers["Authorization"] = f"bearer {tok.json()['access_token']}"
        res = await client.get(f"https://oauth.reddit.com/r/{subreddit}/new", params={"limit": min(limit, 25)}, headers=headers)
        res.raise_for_status()
    return [
        {"platform": "Reddit (official API)", "author": c["data"].get("author", "reddit_user"),
         "text": f"{c['data'].get('title', '')} {c['data'].get('selftext', '')[:1000]}".strip()}
        for c in res.json().get("data", {}).get("children", [])
    ]


async def fetch_x_posts(query: str, limit: int = 10) -> List[Dict[str, Any]]:
    """X API v2 recent search. Requires X_BEARER_TOKEN (paid/limited developer access)."""
    import httpx

    from backend.app.config import settings

    if not settings.X_BEARER_TOKEN:
        raise RuntimeError("X integration is not configured (set X_BEARER_TOKEN).")
    async with httpx.AsyncClient(timeout=10.0, follow_redirects=False) as client:
        res = await client.get(
            "https://api.x.com/2/tweets/search/recent",
            params={"query": query[:256], "max_results": max(10, min(limit, 100))},
            headers={"Authorization": f"Bearer {settings.X_BEARER_TOKEN}"},
        )
        res.raise_for_status()
    return [{"platform": "X (API v2)", "author": t.get("author_id", "x_user"), "text": t.get("text", "")} for t in res.json().get("data", [])]


social_service = SocialAnalysisService()
