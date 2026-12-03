"""Optional multilingual NER integration with truthful availability reporting."""
from __future__ import annotations

from typing import Any, Dict, List


class NERService:
    def __init__(self) -> None:
        self.nlp = None
        self.model_name = None
        try:
            import spacy
            model_name = __import__("os").getenv("NER_MODEL", "xx_ent_wiki_sm")
            self.nlp = spacy.load(model_name)
            self.model_name = model_name
        except Exception:
            self.nlp = None

    def status(self) -> Dict[str, Any]:
        return {"available": self.nlp is not None, "model": self.model_name}

    def extract_locations(self, text: str) -> List[Dict[str, Any]]:
        if self.nlp is None:
            return []
        doc = self.nlp(text[:20000])
        return [
            {"text": ent.text, "label": ent.label_, "start": ent.start_char, "end": ent.end_char}
            for ent in doc.ents
            if ent.label_ in {"GPE", "LOC", "FAC"}
        ]


ner_service = NERService()
