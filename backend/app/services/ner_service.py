"""Genuine multilingual deep-learning NER with incident vs incidental location disambiguation.

Primary model: Babelscape/wikineural-multilingual-ner (Transformers token classification).
Optional fallback: spaCy xx_ent_wiki_sm for scripts/languages outside WikiNEuRAL coverage.
"""
from __future__ import annotations

import logging
import re
from typing import Any, Dict, List, Tuple, cast

from backend.app.config import settings
from backend.app.services.model_cache import model_cache

logger = logging.getLogger("cyberbiaslens.ner")

NORTH_AMERICA_TERMS = {
    "united states", "u.s.", "usa", "us", "canada", "mexico", "north america",
    "america", "washington", "new york", "california", "san francisco", "texas",
    "florida", "ottawa", "toronto", "american",
}
EUROPE_TERMS = {
    "united kingdom", "uk", "britain", "england", "london", "ireland", "france",
    "paris", "germany", "berlin", "hannover", "ukraine", "kyiv", "kiev", "russia",
    "moscow", "st. petersburg", "spain", "madrid", "italy", "rome", "netherlands",
    "poland", "sweden", "norway", "finland", "switzerland", "belgium", "brussels",
    "europe", "european union", "eu", "россия", "украина", "украине", "москва", "москве",
    "киев", "киеве", "deutschland", "frankreich", "españa",
}
ASIA_PACIFIC_TERMS = {
    "india", "mumbai", "delhi", "new delhi", "bengaluru", "bangalore", "hyderabad",
    "china", "beijing", "shanghai", "hong kong", "australia", "sydney", "melbourne",
    "japan", "tokyo", "south korea", "seoul", "north korea", "pyongyang", "taiwan",
    "singapore", "vietnam", "indonesia", "malaysia", "thailand", "philippines",
    "asia", "asia-pacific", "apac", "中国", "北京", "上海", "भारत", "दिल्ली",
}
MIDDLE_EAST_TERMS = {
    "israel", "tel aviv", "iran", "tehran", "saudi arabia", "uae",
    "united arab emirates", "dubai", "qatar", "turkey", "egypt", "jordan",
    "middle east",
}
LATAM_TERMS = {
    "brazil", "sao paulo", "argentina", "colombia", "chile", "peru",
    "latin america", "south america", "méxico", "brasil",
}
AFRICA_TERMS = {
    "nigeria", "zambia", "south africa", "kenya", "ghana", "ethiopia",
    "morocco", "africa",
}

INCIDENT_CUES = (
    "attack", "breach", "hack", "target", "compromis", "hit", "affect", "in ",
    "hospital", "grid", "bank", "agency", "government", "ministry", "telecom",
    "атакова", "энергосет", "afecta", "angriff", "攻击", "लागू", "प्रभावित",
)
INCIDENTAL_CUES = (
    "headquartered", "correspondent", "reported from", "researcher at",
    "analyst in", "conference in", "originating from",
)


def map_entity_to_region(entity_text: str) -> str:
    low = (entity_text or "").strip().lower()
    if not low:
        return "Global"
    for region_name, lexicon in (
        ("North America", NORTH_AMERICA_TERMS),
        ("Europe", EUROPE_TERMS),
        ("Asia-Pacific", ASIA_PACIFIC_TERMS),
        ("Middle East", MIDDLE_EAST_TERMS),
        ("Latin America", LATAM_TERMS),
        ("Africa", AFRICA_TERMS),
    ):
        for term in lexicon:
            if re.search(rf"(?<![a-z0-9]){re.escape(term)}(?![a-z0-9])", low):
                return region_name
    return "Global"


class NERService:
    def __init__(self) -> None:
        self.primary_model_id = settings.NER_MODEL
        self.spacy_model_name = settings.SPACY_NER_MODEL

    @staticmethod
    def _load_wikineural(model_id: str):
        from transformers import (
            AutoModelForTokenClassification,
            AutoTokenizer,
            pipeline,
        )

        src, cache_dir, local_only = model_cache.resolve_hf_source(model_id)
        tok = AutoTokenizer.from_pretrained(src, cache_dir=cache_dir, local_files_only=local_only)
        mod = AutoModelForTokenClassification.from_pretrained(src, cache_dir=cache_dir, local_files_only=local_only)
        hf_pipeline = cast(Any, pipeline)
        return hf_pipeline("ner", model=mod, tokenizer=tok, aggregation_strategy="simple", device=-1)

    @staticmethod
    def _load_spacy(model_name: str):
        import spacy
        return spacy.load(model_name)

    def _get_primary_pipeline(self):
        try:
            return model_cache.get_or_load(
                f"ner_hf::{self.primary_model_id}",
                lambda: self._load_wikineural(self.primary_model_id),
            )
        except Exception as exc:
            logger.warning("Primary WikiNEuRAL NER unavailable (%s)", exc)
            return None

    def _get_spacy_nlp(self):
        try:
            return model_cache.get_or_load(
                f"ner_spacy::{self.spacy_model_name}",
                lambda: self._load_spacy(self.spacy_model_name),
            )
        except Exception as exc:
            logger.warning("Fallback spaCy NER unavailable (%s)", exc)
            return None

    def status(self) -> Dict[str, Any]:
        hf_ok = self._get_primary_pipeline() is not None
        spacy_ok = self._get_spacy_nlp() is not None
        if hf_ok:
            return {"available": True, "provider": "transformers_wikineural", "model": self.primary_model_id, "fallback_available": spacy_ok}
        if spacy_ok:
            return {"available": True, "provider": "spacy", "model": self.spacy_model_name, "fallback_available": False}
        return {"available": False, "provider": "unavailable", "model": None, "fallback_available": False}

    def extract_locations(self, text: str) -> List[Dict[str, Any]]:
        clean = (text or "").strip()
        if not clean:
            return []

        raw_entities: List[Dict[str, Any]] = []
        hf_pipe = self._get_primary_pipeline()
        if hf_pipe is not None:
            try:
                preds = hf_pipe(clean[:4000])
                for p in preds:
                    grp = str(p.get("entity_group") or p.get("entity") or "")
                    if grp in {"LOC", "GPE"}:
                        word = str(p.get("word") or "").strip()
                        if len(word) >= 2 and not word.startswith("##"):
                            raw_entities.append({
                                "text": word,
                                "label": grp,
                                "score": round(float(p.get("score", 0.0)), 4),
                                "start": int(p.get("start", 0)),
                                "end": int(p.get("end", 0)),
                                "source_model": self.primary_model_id,
                            })
            except Exception as exc:
                logger.warning("WikiNEuRAL inference error: %s", exc)

        if not raw_entities:
            nlp = self._get_spacy_nlp()
            if nlp is not None:
                doc = nlp(clean[:10000])
                for ent in doc.ents:
                    if ent.label_ in {"GPE", "LOC", "FAC"} and len(ent.text.strip()) >= 2:
                        raw_entities.append({
                            "text": ent.text.strip(),
                            "label": ent.label_,
                            "score": 0.75,
                            "start": int(ent.start_char),
                            "end": int(ent.end_char),
                            "source_model": self.spacy_model_name,
                        })

        # Disambiguate incident location vs incidental mention using local context window
        lower_full = clean.lower()
        enriched: List[Dict[str, Any]] = []
        for ent in raw_entities:
            s_tight = max(0, ent["start"] - 32)
            e_tight = min(len(lower_full), ent["end"] + 24)
            tight_ctx = lower_full[s_tight:e_tight]
            s = max(0, ent["start"] - 65)
            e = min(len(lower_full), ent["end"] + 65)
            ctx = lower_full[s:e]
            incidental = any(cue in tight_ctx for cue in INCIDENTAL_CUES)
            incident_hit = any(cue in ctx for cue in INCIDENT_CUES) or ent["start"] < 140
            role = "incidental_mention" if incidental else ("incident_location" if incident_hit else "incidental_mention")
            region = map_entity_to_region(ent["text"])
            enriched.append({
                **ent,
                "role": role,
                "region": region,
            })

        return enriched

    def resolve_incident_geography(self, text: str) -> Tuple[str, str, List[Dict[str, Any]], str]:
        """Returns (primary_region, primary_country, extracted_entities, provider_name)."""
        entities = self.extract_locations(text)
        st = self.status()
        provider = st["provider"]
        if not entities:
            return "Unknown", "Unknown", [], provider

        incident_ents = [e for e in entities if e["role"] == "incident_location"] or entities
        # Prefer entities mapping to a specific region over generic Global
        best = max(
            incident_ents,
            key=lambda e: (e["region"] != "Global", e["score"], -e["start"]),
        )
        region = best["region"]
        country = best["text"]
        return region, country, entities, provider


ner_service = NERService()
