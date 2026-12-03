import re
from typing import Any, Dict, List, Tuple

# Core Taxonomy matching IEEE TCSS Dec 2025 Paper
ATTACK_TYPES = [
    "Ransomware", "Phishing", "APT", "Zero-Day", "DDoS",
    "Supply Chain", "Vulnerability", "Data Breach", "Insider Threat", "Malware"
]

INDUSTRIES = [
    "Finance & Banking", "Healthcare", "Technology & Software",
    "Energy & Critical Infrastructure", "Government & Defense",
    "Retail & E-Commerce", "Telecommunications", "Education",
    "Manufacturing", "Transportation & Logistics", "Media & Entertainment",
    "Other / Unspecified",
]

REGIONS = [
    "North America", "Europe", "Asia-Pacific", "Latin America", "Middle East", "Africa", "Global"
]

ATTACK_LEXICONS = {
    "Ransomware": ["ransomware", "encryptor", "lockbit", "blackcat", "alphv", "ransom", "decryptor", "extortion", "double extortion", "leak site", "exfiltrated data"],
    "Phishing": ["phishing", "spear-phishing", "credential harvesting", "smishing", "vishing", "social engineering", "spoofed login", "mfa bypass", "adversary-in-the-middle", "aitm"],
    "APT": ["apt", "nation-state", "advanced persistent threat", "cozy bear", "sandworm", "lazarus", "volt typhoon", "fancy bear", "state-sponsored", "espionage", "cyber warfare", "c2 server"],
    "Zero-Day": ["zero-day", "0-day", "unpatched", "in-the-wild exploitation", "zero day", "actively exploited", "out-of-band patch", "unmitigated"],
    "DDoS": ["ddos", "denial of service", "botnet", "amplification", "volumetric attack", "http/2 rapid reset", "mirai", "syn flood", "reflection attack", "packet flood"],
    "Supply Chain": ["supply chain", "upstream", "backdoor", "dependency confusion", "npm package", "pypi", "trojanized update", "solarwinds", "xz utils", "liblzma", "compromised build"],
    "Vulnerability": ["vulnerability", "cve-", "remote code execution", "rce", "buffer overflow", "privilege escalation", "flaw", "advisory", "patch tuesday", "cvss", "security bypass"],
    "Data Breach": ["data breach", "records exposed", "exfiltration", "stolen credentials", "leak", "unprotected elasticsearch", "database dump", "compromised records", "pii"],
    "Insider Threat": ["insider threat", "disgruntled employee", "sabotage", "rogue employee", "privilege abuse", "whistleblower", "internal espionage", "leaked confidential"],
    "Malware": ["malware", "trojan", "infostealer", "lummac2", "rat", "loader", "stealer", "rootkit", "backdoor", "keylogger", "payload", "c2 beacon"]
}

INDUSTRY_LEXICONS = {
    "Finance & Banking": ["bank", "banking", "financial", "fintech", "cryptocurrency", "swift", "payment", "atm", "securities", "brokerage", "credit union", "visa", "mastercard"],
    "Healthcare": ["hospital", "healthcare", "health", "patient", "clinical", "pharmacy", "medical", "fda", "hipaa", "unitedhealth", "nhs", "medication", "doctor"],
    "Technology & Software": ["microsoft", "google", "apple", "linux", "cloud", "software", "firmware", "aws", "azure", "cisco", "github", "oracle", "vmware", "crowdstrike"],
    "Energy & Critical Infrastructure": ["power grid", "energy", "substation", "pipeline", "water utility", "scada", "ics", "nuclear", "electricity", "refinery", "grid", "oil"],
    "Government & Defense": ["defense", "pentagon", "military", "fbi", "cisa", "nsa", "government", "embassy", "election", "ministry", "parliament", "white house", "nato"],
    "Retail & E-Commerce": ["retail", "e-commerce", "amazon", "target", "shopify", "store", "pos system", "shopping", "point-of-sale", "customer cards"],
    "Telecommunications": ["telecom", "telecommunications", "carrier", "at&t", "verizon", "t-mobile", "5g", "router", "cellular", "broadband", "isp"],
    "Education": ["university", "school", "college", "campus", "district", "students", "academic", "professors", "k-12"],
    "Manufacturing": ["manufacturing", "factory", "industrial", "automotive", "semiconductor", "plant", "assembly line"],
    "Transportation & Logistics": ["airline", "aviation", "maritime", "shipping", "freight", "railway", "transit", "logistics", "port"],
    "Media & Entertainment": ["broadcaster", "media", "publishing", "streaming", "gaming", "newsroom", "entertainment"],
}

REGION_INDICATORS = {
    "North America": ["united states", "u.s.", "usa", "america", "canada", "washington", "new york", "california", "texas", "ottawa"],
    "Europe": ["europe", "united kingdom", "uk", "britain", "germany", "france", "ukraine", "russia", "poland", "netherlands", "brussels", "london", "berlin", "paris", "kyiv"],
    "Asia-Pacific": ["asia", "china", "beijing", "japan", "tokyo", "australia", "sydney", "india", "delhi", "singapore", "taiwan", "south korea", "seoul"],
    "Latin America": ["brazil", "mexico", "colombia", "argentina", "chile", "latin america", "sao paulo"],
    "Middle East": ["middle east", "israel", "iran", "saudi arabia", "uae", "dubai", "tehran", "tel aviv", "qatar"],
    "Africa": ["africa", "nigeria", "south africa", "kenya", "zambia", "egypt", "morocco", "ghana"],
    "Global": ["global", "worldwide", "international", "multinational", "across the globe"]
}

ALARMIST_KEYWORDS = [
    "catastrophic", "apocalypse", "apocalyptic", "bloodbath", "nightmare", "crippling",
    "devastating", "terrifying", "unprecedented", "massive breach", "carnage", "shocking",
    "brink of collapse", "deadly hack", "horrific", "crushing", "doomsday", "out of control",
    "paralyzed", "havoc", "destroying", "pandemonium", "frightening", "cyber armageddon"
]

TECHNICAL_KEYWORDS = [
    "cve-", "cvss", "proof of concept", "poc", "mitre att&ck", "sha256", "yara",
    "buffer overflow", "heap corruption", "privilege escalation", "memory leak", "patch",
    "workaround", "remediation", "reverse engineering", "decompiled", "opcode", "syscall",
    "ioc", "indicators of compromise", "packet capture", "out-of-band hotfix", "registry key",
    "advisory", "unauthenticated rce", "kernel driver", "bsod", "zero-click"
]

class ExtractorService:
    @staticmethod
    def extract_cves(text: str) -> List[str]:
        """Extracts unique CVE identifiers like CVE-2024-3094."""
        matches = re.findall(r"CVE-\d{4}-\d{4,7}", text, re.IGNORECASE)
        # return uppercase deduplicated in order
        seen = set()
        cves = []
        for m in matches:
            u = m.upper()
            if u not in seen:
                seen.add(u)
                cves.append(u)
        return cves

    @staticmethod
    def classify_attack_type(text: str) -> Tuple[str, float]:
        """Scores text against attack lexicons and returns (attack_type, confidence)."""
        lower = text.lower()
        scores: Dict[str, float] = {att: 0.0 for att in ATTACK_TYPES}

        for att, terms in ATTACK_LEXICONS.items():
            for t in terms:
                count = lower.count(t)
                # Give higher weight to exact phrases
                weight = 2.5 if len(t.split()) > 1 else 1.0
                scores[att] += count * weight

        # Check CVE boost for vulnerability/zero-day
        cves = ExtractorService.extract_cves(text)
        if cves:
            scores["Vulnerability"] += len(cves) * 3.0

        best_att = max(scores, key=lambda k: scores[k])
        total_score = sum(scores.values())

        if total_score > 0 and scores[best_att] > 0:
            confidence = round(min(0.98, scores[best_att] / max(1.0, total_score * 0.6)), 2)
            return best_att, confidence
        return "Vulnerability", 0.40

    @staticmethod
    def classify_industry(text: str) -> str:
        lower = text.lower()
        scores = {ind: 0 for ind in INDUSTRIES}
        for ind, terms in INDUSTRY_LEXICONS.items():
            for t in terms:
                scores[ind] += lower.count(t)

        best_ind = max(scores, key=lambda k: scores[k])
        if scores[best_ind] > 0:
            return best_ind
        return "Technology & Software"

    @staticmethod
    def classify_location(text: str) -> Tuple[str, str]:
        lower = text.lower()
        region_scores = {reg: 0 for reg in REGIONS}
        detected_country = "International"

        for reg, terms in REGION_INDICATORS.items():
            for t in terms:
                cnt = lower.count(t)
                if cnt > 0:
                    region_scores[reg] += cnt
                    if detected_country == "International" and t not in ["europe", "asia", "america", "global", "middle east"]:
                        detected_country = t.title()

        best_reg = max(region_scores, key=lambda k: region_scores[k])
        if region_scores[best_reg] > 0:
            return best_reg, detected_country
        return "North America", "United States"

    @staticmethod
    def compute_ssti(text: str) -> Dict[str, Any]:
        """
        Sensationalism vs. Technical Substance Index (SSTI)
        Calculates Alarmist Score (0-100) vs Technical Score (0-100).
        """
        lower = text.lower()
        words = lower.split()
        word_count = max(1, len(words))

        # Alarmist Score
        alarm_cues = []
        alarm_hits = 0
        for kw in ALARMIST_KEYWORDS:
            if kw in lower:
                alarm_cues.append(kw)
                alarm_hits += lower.count(kw)

        # Exclamations and all-caps count
        exclamations = text.count("!")
        all_caps_words = len([w for w in text.split() if len(w) > 3 and w.isupper() and w.isalpha()])

        raw_alarm = (alarm_hits * 18.0) + (exclamations * 8.0) + (all_caps_words * 4.0)
        # Normalize relative to length
        alarmist_score = min(100.0, max(5.0, raw_alarm * (500.0 / max(300, word_count))))

        # Technical Score
        tech_cues = []
        tech_hits = 0
        cves = ExtractorService.extract_cves(text)
        if cves:
            tech_cues.extend(cves)
            tech_hits += len(cves) * 3

        for kw in TECHNICAL_KEYWORDS:
            if kw in lower:
                if kw not in tech_cues:
                    tech_cues.append(kw)
                tech_hits += lower.count(kw)

        raw_tech = tech_hits * 14.0
        technical_score = min(100.0, max(5.0, raw_tech * (500.0 / max(300, word_count))))

        # Quadrant classification
        if alarmist_score >= 60.0 and technical_score < 45.0:
            quadrant = "Clickbait Alarmism"
            framing = "Sensational/Alarmist"
        elif technical_score >= 65.0 and alarmist_score < 50.0:
            quadrant = "Dry Cyber Intel"
            framing = "Technical/Substantive"
        elif technical_score >= 50.0 and alarmist_score >= 50.0:
            quadrant = "Sensationalized Technical Intel"
            framing = "Sensational/Alarmist"
        elif technical_score >= 45.0 and alarmist_score < 50.0:
            quadrant = "Balanced Threat Intelligence"
            framing = "Balanced/Neutral"
        else:
            quadrant = "Surface Summary"
            framing = "Balanced/Neutral"

        # Sentiment estimation (-1.0 to +1.0)
        sentiment = -0.15
        if alarmist_score > 70:
            sentiment -= 0.50
        elif alarmist_score > 40:
            sentiment -= 0.25
        if technical_score > 70:
            sentiment += 0.10

        return {
            "alarmist_score": round(alarmist_score, 1),
            "technical_score": round(technical_score, 1),
            "ssti_quadrant": quadrant,
            "framing": framing,
            "alarmist_cues": list(set(alarm_cues))[:8],
            "technical_cues": list(set(tech_cues))[:8],
            "sentiment_score": round(max(-1.0, min(1.0, sentiment)), 2)
        }

    @staticmethod
    def calculate_significance_score(text: str, attack_type: str, industry: str) -> int:
        """
        Calculates significance score on a 0-5 scale based on empirical paper guidelines:
        0 = Negligible / Theoretical PoC
        1 = Minor / Localized single system patch
        2 = Moderate single organization impact
        3 = High major breach / multi-organization impact
        4 = Critical systemic risk / critical infrastructure disruption
        5 = Catastrophic national security / global supply chain paralysis
        """
        lower = text.lower()
        score = 2  # default base

        cves = ExtractorService.extract_cves(text)
        if len(cves) >= 2 or "actively exploited" in lower or "zero-day" in lower:
            score += 1

        # High-impact industries
        if industry in ["Energy & Critical Infrastructure", "Healthcare", "Government & Defense"]:
            score += 1

        # Massive scale indicators
        critical_markers = ["billions", "millions of victims", "nationwide", "global outage", "paralyzed hospitals", "power grid", "national security", "fbi warning", "critical infrastructure"]
        for marker in critical_markers:
            if marker in lower:
                score += 1
                break

        # Catastrophic markers
        if any(cat in lower for cat in ["collapse", "blackout", "catastrophic", "bricked millions", "8.5 million", "supply chain backdoor in linux"]):
            score = max(score, 5)

        # Low-impact markers
        if any(low in lower for low in ["theoretical", "minor update", "routine patch", "informational only", "no evidence of exploitation"]):
            score = min(score, 1)

        return min(5, max(0, score))

    @classmethod
    def analyze_full_text(cls, text: str, domain: str = "unknown.com") -> Dict[str, Any]:
        """Full extraction pipeline for incoming text or URL contents."""
        attack_type, confidence = cls.classify_attack_type(text)
        industry = cls.classify_industry(text)
        region, country = cls.classify_location(text)
        cves = cls.extract_cves(text)
        ssti = cls.compute_ssti(text)
        significance = cls.calculate_significance_score(text, attack_type, industry)

        return {
            "attack_type": attack_type,
            "attack_type_confidence": confidence,
            "affected_industry": industry,
            "location": region,
            "country": country,
            "cve_ids": cves,
            "significance_score": significance,
            "framing": ssti["framing"],
            "alarmist_score": ssti["alarmist_score"],
            "technical_score": ssti["technical_score"],
            "ssti_quadrant": ssti["ssti_quadrant"],
            "sentiment_score": ssti["sentiment_score"],
            "alarmist_cues": ssti["alarmist_cues"],
            "technical_cues": ssti["technical_cues"]
        }
