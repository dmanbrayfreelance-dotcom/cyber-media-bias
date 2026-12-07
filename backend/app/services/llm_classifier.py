"""Genuine generative LLM classification provider (OpenAI API or local Qwen2.5-0.5B-Instruct).

Never substitutes keyword rules as LLM output. If disabled, raises LLMConfigurationError.
If an enabled LLM fails to produce valid structured output, raises LLMInferenceError.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import time
from collections import OrderedDict
from typing import Any, Dict, Optional

import httpx

from backend.app.config import settings
from backend.app.services.extractor import ATTACK_TYPES, INDUSTRIES, REGIONS
from backend.app.services.model_cache import model_cache

logger = logging.getLogger("cyberbiaslens.llm")

ALLOWED_ATTACKS = list(ATTACK_TYPES) + ["Unspecified"]
ALLOWED_INDUSTRIES = list(INDUSTRIES)
ALLOWED_REGIONS = list(REGIONS) + ["Unknown"]


class LLMConfigurationError(RuntimeError):
    pass


class LLMInferenceError(RuntimeError):
    pass


def _canonicalize(value: Any, allowed: list[str], fallback: str) -> str:
    raw = str(value or "").strip()
    if not raw:
        return fallback
    low = raw.lower()
    for item in allowed:
        if item.lower() == low:
            return item
    for item in allowed:
        if item.lower() in low or low in item.lower():
            return item
    # Targeted synonym normalization for common generative model phrasings
    if allowed is ALLOWED_INDUSTRIES:
        if any(k in low for k in ("tech", "software", "it", "cloud", "cyber")):
            return "Technology & Software"
        if any(k in low for k in ("gov", "military", "defense", "public")):
            return "Government & Defense"
        if any(k in low for k in ("bank", "financ", "crypto", "payment")):
            return "Finance & Banking"
        if any(k in low for k in ("health", "hospital", "medical")):
            return "Healthcare"
        if any(k in low for k in ("energy", "utility", "power", "grid", "oil", "water")):
            return "Energy & Critical Infrastructure"
        if any(k in low for k in ("telecom", "carrier", "mobile")):
            return "Telecommunications"
        if any(k in low for k in ("retail", "commerce", "shop")):
            return "Retail & E-Commerce"
        if any(k in low for k in ("educat", "university", "school")):
            return "Education"
        if any(k in low for k in ("manufactur", "factory", "industrial")):
            return "Manufacturing"
        if any(k in low for k in ("transport", "airline", "shipping", "logistics")):
            return "Transportation & Logistics"
        if any(k in low for k in ("media", "news", "entertain")):
            return "Media & Entertainment"
    if allowed is ALLOWED_ATTACKS:
        if "ransom" in low or "extort" in low:
            return "Ransomware"
        if "phish" in low or "social engineering" in low:
            return "Phishing"
        if "zero" in low or "0-day" in low:
            return "Zero-Day"
        if "supply" in low:
            return "Supply Chain"
        if "apt" in low or "nation" in low or "espionage" in low or "state" in low:
            return "APT"
        if "ddos" in low or "denial" in low:
            return "DDoS"
        if "insider" in low:
            return "Insider Threat"
        if "breach" in low or "leak" in low or "exfiltrat" in low:
            return "Data Breach"
        if "vuln" in low or "cve" in low or "flaw" in low or "rce" in low:
            return "Vulnerability"
        if "malware" in low or "trojan" in low or "stealer" in low:
            return "Malware"
    if allowed is ALLOWED_REGIONS:
        if any(k in low for k in ("us", "united states", "america", "canada")):
            return "North America"
        if any(k in low for k in ("eu", "europe", "uk", "germany", "france", "ukraine", "russia")):
            return "Europe"
        if any(k in low for k in ("asia", "china", "india", "japan", "australia", "korea")):
            return "Asia-Pacific"
        if any(k in low for k in ("middle east", "israel", "iran", "uae", "saudi")):
            return "Middle East"
        if any(k in low for k in ("latin", "brazil", "mexico", "argentina")):
            return "Latin America"
        if any(k in low for k in ("africa", "nigeria", "kenya")):
            return "Africa"
        if any(k in low for k in ("global", "worldwide", "international", "multiple")):
            return "Global"
    return fallback


_BASELINE_SYSTEM_PROMPT = (
    "Classify whether the text is cybersecurity news and extract JSON with keys: "
    "cybersecurity_relevant (bool), attack_type, affected_industry, event_significance (0-5 int), "
    "location (North America|Europe|Asia-Pacific|Latin America|Middle East|Africa|Global|Unknown), "
    "country, confidence (0-1 float), metadata_summary.\n"
    f"attack_type choices: {', '.join(ALLOWED_ATTACKS)}.\n"
    f"affected_industry choices: {', '.join(ALLOWED_INDUSTRIES)}.\n"
    "If the text is sports, cooking, weather, or general finance without cyber incidents, set cybersecurity_relevant to false.\n"
    'Example non-cyber JSON: {"cybersecurity_relevant": false, "attack_type": "Unspecified", "affected_industry": "Other / Unspecified", "event_significance": 0, "location": "Unknown", "country": "Unknown", "confidence": 0.9, "metadata_summary": "Not cybersecurity related."}\n'
    "Respond with ONLY raw JSON."
)

# Canonical definitions + strictly train-split exemplars (zero val/test overlap).
_IMPROVED_SYSTEM_PROMPT = (
    "Return ONLY valid JSON classifying the text with exact keys in this order: "
    "cybersecurity_relevant, attack_type, affected_industry, event_significance, location, country, confidence, metadata_summary.\n"
    "Allowed attack_type:\n"
    "- Zero-Day: unpatched/0-day or actively exploited bug\n"
    "- Vulnerability: CVE, flaw, RCE/SQLi bug, vendor patch advisory\n"
    "- APT: nation-state espionage (China/Russia/Iran/NK, Volt/Salt Typhoon)\n"
    "- Ransomware: extortion, encrypted systems, LockBit/ransom demand\n"
    "- Phishing: spoofed login, BEC/payment redirect, scam texts/social engineering\n"
    "- Supply Chain: compromised npm/PyPI package, vendor/CI-CD build\n"
    "- Malware: trojan, APK/infostealer, loader, C2 botnet payload\n"
    "- DDoS: denial of service, volumetric traffic flood, service outage\n"
    "- Data Breach: exposed database, stolen PII/customer records leak\n"
    "- Insider Threat: stolen internal API keys, insider/privilege/cloud misconfig\n"
    "- Unspecified: only if non-cyber or unclear\n"
    f"Allowed affected_industry: {', '.join(ALLOWED_INDUSTRIES)}. "
    "(Use Technology & Software for vendors/OS/cloud/apps; Government & Defense for ministries/FBI/CISA/elections/military; Finance & Banking only for banks/payments/crypto.)\n"
    "Allowed location: North America|Europe|Asia-Pacific|Latin America|Middle East|Africa|Global|Unknown.\n"
    "Non-cyber sports/food/weather/finance news => cybersecurity_relevant: false.\n"
    "Examples:\n"
    '1) "2 Zero-Day Bugs in Microsoft\'s Nov. Update Under Active Exploit" -> {"cybersecurity_relevant":true,"attack_type":"Zero-Day","affected_industry":"Technology & Software","event_significance":4,"location":"Global","country":"Global","confidence":0.92,"metadata_summary":"Active Windows zero-day."}\n'
    '2) "Cisco Warns of Exploitation of Decade-Old ASA WebVPN Vulnerability" -> {"cybersecurity_relevant":true,"attack_type":"Vulnerability","affected_industry":"Technology & Software","event_significance":3,"location":"Global","country":"Global","confidence":0.88,"metadata_summary":"Cisco ASA vulnerability advisory."}\n'
    '3) "China Accuses U.S. of Fabricating Volt Typhoon to Hide Its Own Hacking Campaigns" -> {"cybersecurity_relevant":true,"attack_type":"APT","affected_industry":"Government & Defense","event_significance":3,"location":"North America","country":"United States","confidence":0.9,"metadata_summary":"State APT attribution dispute."}\n'
    '4) "London hospitals face continued disruption after ransomware attack" -> {"cybersecurity_relevant":true,"attack_type":"Ransomware","affected_industry":"Healthcare","event_significance":4,"location":"Europe","country":"United Kingdom","confidence":0.95,"metadata_summary":"UK hospital ransomware disruption."}\n'
    '5) "North Korean Hackers Targeting Developers with Malicious npm Packages" -> {"cybersecurity_relevant":true,"attack_type":"Supply Chain","affected_industry":"Technology & Software","event_significance":4,"location":"Asia-Pacific","country":"North Korea","confidence":0.9,"metadata_summary":"Malicious npm supply-chain campaign."}\n'
    '6) "Cloudflare Thwarts Largest-Ever 3.8 Tbps DDoS Attack Targeting Global Sectors" -> {"cybersecurity_relevant":true,"attack_type":"DDoS","affected_industry":"Technology & Software","event_significance":4,"location":"Global","country":"Global","confidence":0.93,"metadata_summary":"Record 3.8 Tbps DDoS mitigated."}\n'
    '7) "Local bakery opens second downtown branch with sourdough menu" -> {"cybersecurity_relevant":false,"attack_type":"Unspecified","affected_industry":"Other / Unspecified","event_significance":0,"location":"Unknown","country":"Unknown","confidence":0.97,"metadata_summary":"Non-cyber retail news."}'
)


def _extract_first_json_object(raw_text: str) -> Dict[str, Any]:
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    else:
        brace_match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if brace_match:
            cleaned = brace_match.group(0)
        elif cleaned.startswith("{") and "}" not in cleaned:
            cleaned = cleaned.rstrip(", ") + "}"
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Handle truncated trailing metadata_summary string if max_new_tokens cuts off final key
        if cleaned.startswith("{") and '"cybersecurity_relevant"' in cleaned:
            repaired = re.sub(r',\s*"metadata_summary"\s*:.*$', "", cleaned, flags=re.DOTALL)
            if not repaired.endswith("}"):
                repaired = repaired.rstrip(", \n\"") + "}"
            return json.loads(repaired)
        raise


class LLMClassifier:
    def __init__(self) -> None:
        self.api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.openai_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
        self.openai_enabled = bool(self.api_key) and os.getenv("ENABLE_LLM_CLASSIFICATION", "false").lower() in {"1", "true", "yes"}
        self.local_model_id = os.getenv("LOCAL_LLM_MODEL", settings.LOCAL_LLM_MODEL).strip()
        self.local_enabled = os.getenv("ENABLE_LOCAL_LLM", "true" if settings.ENABLE_LOCAL_LLM else "false").lower() in {"1", "true", "yes"}
        self._result_cache: OrderedDict[str, Dict[str, Any]] = OrderedDict()

    @property
    def enabled(self) -> bool:
        return self.openai_enabled or self.local_enabled

    @property
    def active_provider(self) -> str:
        if self.openai_enabled:
            return "openai"
        if self.local_enabled:
            return "local_qwen_instruct"
        return "none"

    @property
    def model(self) -> Optional[str]:
        if self.openai_enabled:
            return self.openai_model
        if self.local_enabled:
            return self.local_model_id
        return None

    def status(self) -> Dict[str, Any]:
        return {
            "enabled": self.enabled,
            "provider": self.active_provider,
            "model": self.model,
        }

    @staticmethod
    def _load_local_qwen(model_id: str):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        src, cache_dir, local_only = model_cache.resolve_hf_source(model_id)
        tokenizer = AutoTokenizer.from_pretrained(src, cache_dir=cache_dir, local_files_only=local_only)
        model = AutoModelForCausalLM.from_pretrained(
            src,
            cache_dir=cache_dir,
            local_files_only=local_only,
            dtype=torch.float32,
        )
        model.eval()
        return tokenizer, model, torch

    def _run_local_qwen(self, text: str, prompt_mode: str = "baseline") -> Dict[str, Any]:
        import numpy as np

        t0 = time.perf_counter()
        try:
            tokenizer, model, torch = model_cache.get_or_load(
                f"qwen::{self.local_model_id}",
                lambda: self._load_local_qwen(self.local_model_id),
            )
        except Exception as exc:
            raise LLMInferenceError(f"Local generative model failed to load: {exc}") from exc

        system_prompt = _BASELINE_SYSTEM_PROMPT if prompt_mode == "baseline" else _IMPROVED_SYSTEM_PROMPT
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Text: {text[:1800]}"},
        ]
        prompt_str = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = tokenizer(prompt_str, return_tensors="pt", truncation=True, max_length=1280)

        with torch.no_grad():
            gen_out = model.generate(
                **inputs,
                max_new_tokens=96 if prompt_mode != "baseline" else 110,
                do_sample=False,
                pad_token_id=tokenizer.eos_token_id,
                output_scores=True,
                return_dict_in_generate=True,
            )
        gen_ids = gen_out.sequences[0][inputs["input_ids"].shape[1]:]
        raw_output = tokenizer.decode(gen_ids, skip_special_tokens=True).strip()
        latency_ms = round((time.perf_counter() - t0) * 1000.0, 1)

        token_prob = None
        try:
            trans = model.compute_transition_scores(gen_out.sequences, gen_out.scores, normalize_logits=True)
            finite_scores = trans[0][torch.isfinite(trans[0])].cpu().numpy()
            if len(finite_scores) > 0:
                token_prob = round(float(np.clip(np.exp(np.mean(finite_scores)), 0.0, 1.0)), 4)
        except Exception:
            token_prob = None

        try:
            parsed = _extract_first_json_object(raw_output)
        except Exception as exc:
            raise LLMInferenceError(f"Local LLM returned unparseable structured output: {raw_output[:180]}") from exc

        formatted = self._validate_and_format(
            parsed,
            provider="local_qwen_instruct",
            model_name=self.local_model_id,
            latency_ms=latency_ms,
            token_confidence=token_prob,
            prompt_mode=prompt_mode,
        )
        return formatted

    def translate_local(self, text: str, source_lang: str) -> str:
        """Translate short text to English with the local Qwen model (no data leaves the machine)."""
        if not self.local_enabled:
            return ""
        tokenizer, model, torch = model_cache.get_or_load(
            f"qwen::{self.local_model_id}",
            lambda: self._load_local_qwen(self.local_model_id),
        )
        messages = [
            {"role": "system", "content": "You are a translator. Translate the user's text into English. Output only the English translation."},
            {"role": "user", "content": text[:800]},
        ]
        prompt_str = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = tokenizer(prompt_str, return_tensors="pt", truncation=True, max_length=1024)
        with torch.no_grad():
            out = model.generate(**inputs, max_new_tokens=160, do_sample=False, pad_token_id=tokenizer.eos_token_id)
        return tokenizer.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()

    @staticmethod
    def _validate_and_format(
        result: Dict[str, Any],
        provider: str,
        model_name: str,
        latency_ms: float,
        token_confidence: Optional[float] = None,
        prompt_mode: str = "improved",
    ) -> Dict[str, Any]:
        rel_raw = result.get("cybersecurity_relevant")
        if isinstance(rel_raw, str):
            relevant = rel_raw.strip().lower() in {"true", "yes", "1"}
        else:
            relevant = bool(rel_raw)

        try:
            significance = int(round(float(result.get("event_significance", 2))))
        except (TypeError, ValueError) as exc:
            raise LLMInferenceError("LLM returned invalid event_significance.") from exc
        significance = max(0, min(5, significance))

        try:
            self_confidence = float(result.get("confidence", 0.7))
        except (TypeError, ValueError):
            self_confidence = 0.7
        self_confidence = round(max(0.0, min(1.0, self_confidence)), 3)
        confidence = self_confidence
        if token_confidence is not None:
            confidence = round(0.65 * float(token_confidence) + 0.35 * self_confidence, 3)

        attack_type = _canonicalize(result.get("attack_type"), ALLOWED_ATTACKS, "Unspecified")
        industry = _canonicalize(result.get("affected_industry"), ALLOWED_INDUSTRIES, "Other / Unspecified")
        location = _canonicalize(result.get("location"), ALLOWED_REGIONS, "Unknown")
        country = str(result.get("country") or "Unknown").strip() or "Unknown"
        metadata_summary = str(result.get("metadata_summary") or "").strip()[:300]

        return {
            "cybersecurity_relevant": relevant,
            "attack_type": attack_type,
            "affected_industry": industry,
            "event_significance": significance,
            "location": location,
            "country": country,
            "confidence": confidence,
            "self_reported_confidence": self_confidence,
            "token_confidence": token_confidence,
            "metadata": {
                "summary": metadata_summary,
                "latency_ms": latency_ms,
                "inference_type": "generative_instruction_llm",
                "prompt_mode": prompt_mode,
            },
            "provider": provider,
            "model": model_name,
        }

    async def classify(self, text: str, prompt_mode: str = "baseline") -> Dict[str, Any]:
        if not self.enabled:
            raise LLMConfigurationError("LLM classification is disabled and no local/external LLM provider is enabled.")

        clean_text = (text or "").strip()
        if not clean_text:
            raise LLMInferenceError("Input text is empty.")

        cache_key = hashlib.sha256(f"{self.active_provider}:{self.model}:{prompt_mode}:{clean_text[:3000]}".encode("utf-8")).hexdigest()
        if cache_key in self._result_cache:
            self._result_cache.move_to_end(cache_key)
            return dict(self._result_cache[cache_key])

        if self.openai_enabled:
            t0 = time.perf_counter()
            schema = {
                "cybersecurity_relevant": "boolean",
                "attack_type": ALLOWED_ATTACKS,
                "affected_industry": ALLOWED_INDUSTRIES,
                "event_significance": "integer 0 through 5",
                "location": ALLOWED_REGIONS,
                "country": "string",
                "confidence": "number 0 through 1",
                "metadata_summary": "short string",
            }
            payload = {
                "model": self.openai_model,
                "temperature": 0,
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": "Classify cybersecurity reporting. Return only JSON matching this schema: " + json.dumps(schema)},
                    {"role": "user", "content": clean_text[:20000]},
                ],
            }
            headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
            try:
                async with httpx.AsyncClient(timeout=httpx.Timeout(30.0, connect=5.0)) as client:
                    response = await client.post("https://api.openai.com/v1/chat/completions", json=payload, headers=headers)
                    response.raise_for_status()
                    content = response.json()["choices"][0]["message"]["content"]
                    result = json.loads(content)
            except (httpx.HTTPError, KeyError, IndexError, json.JSONDecodeError) as exc:
                raise LLMInferenceError("The configured OpenAI LLM could not return a valid structured classification.") from exc
            formatted = self._validate_and_format(
                result,
                provider="openai",
                model_name=self.openai_model,
                latency_ms=round((time.perf_counter() - t0) * 1000.0, 1),
                prompt_mode="openai_json",
            )
        else:
            import asyncio
            formatted = await asyncio.to_thread(self._run_local_qwen, clean_text, prompt_mode)

        self._result_cache[cache_key] = formatted
        if len(self._result_cache) > 256:
            self._result_cache.popitem(last=False)
        return dict(formatted)


def resolve_hybrid_classification(
    llm_result: Optional[Dict[str, Any]],
    ml_attack_pred: Optional[Dict[str, Any]],
    ml_industry_pred: Optional[Dict[str, Any]],
    attack_llm_conf_threshold: float = 0.72,
    industry_llm_conf_threshold: float = 0.78,
) -> Dict[str, Any]:
    """Combines generative LLM output with trained classical ML models transparently.

    Never silently relabels ML fallback as LLM output: both raw LLM predictions,
    standalone ML predictions, hybrid decisions, and exact decision provenance
    are returned alongside an explicit disclosure.
    """
    llm_att = (llm_result or {}).get("attack_type") or "Unspecified"
    llm_ind = (llm_result or {}).get("affected_industry") or "Other / Unspecified"
    llm_conf = float((llm_result or {}).get("confidence") or 0.0)

    ml_att = (ml_attack_pred or {}).get("predicted_attack_type")
    ml_att_conf = float((ml_attack_pred or {}).get("confidence") or 0.0)
    ml_ind = (ml_industry_pred or {}).get("predicted_industry")
    ml_ind_conf = float((ml_industry_pred or {}).get("confidence") or 0.0)

    if llm_result is None and ml_att:
        att_final = ml_att
        att_source = "ml_fallback_llm_unavailable"
        att_conf = round(ml_att_conf, 3)
    elif ml_att and (llm_att == "Unspecified" or (llm_conf < attack_llm_conf_threshold and ml_att_conf >= llm_conf)):
        att_final = ml_att
        att_source = "ml_fallback_llm_unspecified" if llm_att == "Unspecified" else "ml_fallback_low_llm_confidence"
        att_conf = round(ml_att_conf, 3)
    else:
        att_final = llm_att
        att_source = "llm_ml_agree" if ml_att == llm_att else "llm_primary"
        att_conf = round(max(llm_conf, ml_att_conf) if ml_att == llm_att else llm_conf, 3)

    if llm_result is None and ml_ind:
        ind_final = ml_ind
        ind_source = "ml_fallback_llm_unavailable"
    elif ml_ind and (llm_ind == "Other / Unspecified" or (llm_conf < industry_llm_conf_threshold and ml_ind_conf >= 0.45)):
        ind_final = ml_ind
        ind_source = "ml_fallback_llm_unspecified" if llm_ind == "Other / Unspecified" else "ml_fallback_low_llm_confidence"
    else:
        ind_final = llm_ind
        ind_source = "llm_ml_agree" if ml_ind == llm_ind else "llm_primary"

    return {
        "attack_type": att_final,
        "attack_type_confidence": att_conf,
        "attack_type_source": att_source,
        "llm_attack_type": llm_att,
        "ml_attack_type": ml_att,
        "affected_industry": ind_final,
        "affected_industry_source": ind_source,
        "llm_affected_industry": llm_ind,
        "ml_affected_industry": ml_ind,
        "ml_industry_confidence": round(ml_ind_conf, 3) if ml_ind else None,
        "hybrid_disclosure": (
            f"Attack={att_final} (source={att_source}; LLM={llm_att}@{llm_conf:.2f}, ML={ml_att}@{ml_att_conf:.2f}); "
            f"Industry={ind_final} (source={ind_source}; LLM={llm_ind}, ML={ml_ind}@{ml_ind_conf:.2f})."
        ),
    }


llm_classifier = LLMClassifier()
