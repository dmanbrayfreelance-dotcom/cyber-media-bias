import asyncio
import ipaddress
import re
import socket
from html.parser import HTMLParser
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urljoin, urlparse


class IngestionError(RuntimeError):
    """Raised when externally supplied content cannot be fetched safely."""


class UnsafeURLError(IngestionError):
    """Raised when a URL targets a prohibited network destination."""


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text_parts = []
        self.in_script = False
        self.title = ""
        self.in_title = False

    def handle_starttag(self, tag, attrs):
        if tag in ["script", "style", "noscript"]:
            self.in_script = True
        if tag == "title":
            self.in_title = True

    def handle_endtag(self, tag):
        if tag in ["script", "style", "noscript"]:
            self.in_script = False
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title and not self.title:
            self.title = data.strip()
        if not self.in_script:
            clean = data.strip()
            if clean:
                self.text_parts.append(clean)

    def get_text(self) -> str:
        return " ".join(self.text_parts)

class IngestionService:
    MAX_URL_LENGTH = 2048
    MAX_RESPONSE_BYTES = 1_000_000
    MAX_REDIRECTS = 3
    HTML_CONTENT_TYPES = {"text/html", "application/xhtml+xml"}
    RSS_CONTENT_TYPES = {
        "application/rss+xml",
        "application/atom+xml",
        "application/xml",
        "text/xml",
    }

    @staticmethod
    def _assert_public_ip(address: str) -> None:
        try:
            parsed_ip = ipaddress.ip_address(address)
        except ValueError as exc:
            raise UnsafeURLError("The URL resolves to an invalid network address.") from exc

        if not parsed_ip.is_global or parsed_ip.is_multicast or parsed_ip.is_unspecified:
            raise UnsafeURLError("Private, loopback, link-local, and reserved network addresses are not allowed.")
        mapped = getattr(parsed_ip, "ipv4_mapped", None)
        if mapped is not None and not mapped.is_global:
            raise UnsafeURLError("Private, loopback, link-local, and reserved network addresses are not allowed.")

    @classmethod
    async def _validate_public_url(cls, url: str) -> str:
        candidate = url.strip()
        if not candidate:
            raise UnsafeURLError("A URL is required.")
        if len(candidate) > cls.MAX_URL_LENGTH:
            raise UnsafeURLError("The URL exceeds the maximum supported length.")
        if "://" not in candidate:
            candidate = f"https://{candidate}"

        parsed = urlparse(candidate)
        if parsed.scheme not in {"http", "https"}:
            raise UnsafeURLError("Only HTTP and HTTPS URLs are supported.")
        if not parsed.hostname:
            raise UnsafeURLError("The URL must include a host name.")
        if parsed.username or parsed.password:
            raise UnsafeURLError("Credential-bearing URLs are not allowed.")
        try:
            _ = parsed.port
        except ValueError as exc:
            raise UnsafeURLError("The URL contains an invalid port.") from exc

        host = parsed.hostname.rstrip(".").lower()
        if host in {"localhost", "localhost.localdomain"} or host.endswith((".local", ".internal", ".localhost")):
            raise UnsafeURLError("Local network destinations are not allowed.")

        try:
            ipaddress.ip_address(host)
        except ValueError:
            try:
                loop = asyncio.get_running_loop()
                address_info = await loop.getaddrinfo(
                    host,
                    parsed.port or (443 if parsed.scheme == "https" else 80),
                    type=socket.SOCK_STREAM,
                )
            except OSError as exc:
                raise IngestionError("The URL host could not be resolved.") from exc

            resolved_addresses = {str(item[4][0]) for item in address_info}
            if not resolved_addresses:
                raise IngestionError("The URL host could not be resolved.") from None
            for address in resolved_addresses:
                cls._assert_public_ip(address)
        else:
            cls._assert_public_ip(host)

        return candidate

    @classmethod
    async def _fetch_bytes(cls, url: str, allowed_content_types: set[str]) -> Tuple[str, bytes, str]:
        """Fetches public content while validating every redirect target."""
        import httpx

        current_url = await cls._validate_public_url(url)
        headers = {
            "User-Agent": "CyberBiasLens/1.0 (research prototype)",
            "Accept": ", ".join(sorted(allowed_content_types)),
        }
        timeout = httpx.Timeout(8.0, connect=3.0)
        redirect_codes = {301, 302, 303, 307, 308}
        seen_urls = set()

        try:
            async with httpx.AsyncClient(timeout=timeout, follow_redirects=False) as client:
                for _ in range(cls.MAX_REDIRECTS + 1):
                    if current_url in seen_urls:
                        raise IngestionError("The remote server returned a redirect loop.")
                    seen_urls.add(current_url)

                    async with client.stream("GET", current_url, headers=headers) as response:
                        if response.status_code in redirect_codes:
                            location = response.headers.get("location")
                            if not location:
                                raise IngestionError("The remote server returned an invalid redirect.")
                            current_url = await cls._validate_public_url(urljoin(current_url, location))
                            continue

                        if response.status_code != 200:
                            raise IngestionError(f"The remote server returned HTTP {response.status_code}.")

                        content_type = response.headers.get("content-type", "").split(";", 1)[0].strip().lower()
                        if content_type not in allowed_content_types:
                            raise IngestionError("The remote server did not return an allowed content type.")

                        content_length = response.headers.get("content-length")
                        if content_length:
                            try:
                                if int(content_length) > cls.MAX_RESPONSE_BYTES:
                                    raise IngestionError("The remote response is too large to analyze.")
                            except ValueError:
                                pass

                        response_body = bytearray()
                        async for chunk in response.aiter_bytes():
                            response_body.extend(chunk)
                            if len(response_body) > cls.MAX_RESPONSE_BYTES:
                                raise IngestionError("The remote response is too large to analyze.")

                        if not response_body:
                            raise IngestionError("The remote response did not contain usable content.")
                        return current_url, bytes(response_body), content_type
        except IngestionError:
            raise
        except httpx.HTTPError as exc:
            raise IngestionError("The article could not be retrieved.") from exc

        raise IngestionError("The remote server exceeded the redirect limit.")

    @staticmethod
    def normalize_domain(url_or_domain: str) -> str:
        """
        Extracts clean domain name using regex https?://([^/]+)
        as described in the research paper methodology.
        """
        if not url_or_domain:
            return "unknown.com"

        url = url_or_domain.strip().lower()
        if not (url.startswith("http://") or url.startswith("https://")):
            url = "https://" + url

        match = re.search(r"https?://([^/:]+)", url)
        if match:
            domain = match.group(1)
            # Remove leading www.
            if domain.startswith("www."):
                domain = domain[4:]
            return domain
        return "unknown.com"

    @staticmethod
    def get_source_name_from_domain(domain: str) -> str:
        domain_map = {
            "bleepingcomputer.com": "BleepingComputer",
            "krebsonsecurity.com": "Krebs on Security",
            "theregister.com": "The Register",
            "darkreading.com": "Dark Reading",
            "securityweek.com": "SecurityWeek",
            "threatpost.com": "Threatpost",
            "wired.com": "Wired",
            "bbc.com": "BBC News",
            "bbc.co.uk": "BBC News",
            "reuters.com": "Reuters",
            "cnn.com": "CNN Tech",
            "zdnet.com": "ZDNet",
            "techcrunch.com": "TechCrunch",
            "arstechnica.com": "Ars Technica",
            "thehackernews.com": "The Hacker News",
            "cybersecuritydive.com": "Cybersecurity Dive",
            "benzinga.com": "Benzinga",
            "dailymail.co.uk": "Daily Mail",
            "msn.com": "MSN",
            "theguardian.com": "The Guardian",
            "ndtv.com": "NDTV",
            "thestack.technology": "The Stack",
            "nextgov.com": "Nextgov/FCW",
            "timesofindia.indiatimes.com": "Times of India",
            "wsj.com": "The Wall Street Journal",
            "foxnews.com": "Fox News",
            "cnbc.com": "CNBC",
            "cbsnews.com": "CBS News",
            "seekingalpha.com": "Seeking Alpha",
            "livemint.com": "Mint",
            "marketwatch.com": "MarketWatch",
        }
        return domain_map.get(domain, domain.capitalize())

    @staticmethod
    def clean_html(html_content: str) -> Dict[str, str]:
        parser = TextExtractor()
        try:
            parser.feed(html_content)
            title = parser.title or "Cybersecurity Advisory / Report"
            body = parser.get_text()
            return {"title": title, "body": body}
        except Exception:
            # Fallback simple regex cleaner
            clean = re.sub(r"<[^>]+>", " ", html_content)
            clean = re.sub(r"\s+", " ", clean).strip()
            return {"title": "Cybersecurity Report", "body": clean}

    @classmethod
    async def fetch_url_content(cls, url: str) -> Dict[str, Any]:
        """Fetches an article from a validated public destination."""
        final_url, response_body, _ = await cls._fetch_bytes(url, cls.HTML_CONTENT_TYPES)
        cleaned = cls.clean_html(response_body.decode("utf-8", errors="replace"))
        if len(cleaned["body"].strip()) < 10:
            raise IngestionError("The article did not contain enough readable text to analyze.")

        domain = cls.normalize_domain(final_url)
        return {
            "url": final_url,
            "domain": domain,
            "source": cls.get_source_name_from_domain(domain),
            "title": cleaned["title"],
            "body": cleaned["body"][:10000],
        }

    # Local model coverage (documented by the model cards of the models actually used).
    NER_LANGS = {"en", "de", "es", "fr", "it", "nl", "pl", "pt", "ru"}          # Babelscape/wikineural-multilingual-ner
    SENTIMENT_LANGS = {"en", "de", "es", "fr", "it", "nl"}                      # nlptown/bert-base-multilingual-uncased-sentiment
    _STOPWORDS = {
        "en": {"the", "and", "of", "to", "in", "is", "was", "for", "on", "with", "by", "that", "from", "has", "have", "are", "were", "after", "said"},
        "de": {"der", "die", "das", "und", "ist", "nicht", "mit", "von", "den", "dem", "ein", "eine", "einen", "auf", "für", "haben", "hat", "wurde", "wurden", "nach", "sich", "auch", "bei", "des", "zu", "im"},
        "fr": {"le", "la", "les", "et", "des", "du", "un", "une", "est", "dans", "pour", "par", "sur", "avec", "qui", "ont", "été", "au", "aux", "ce", "une", "selon", "pas", "leurs"},
        "es": {"el", "la", "los", "las", "y", "del", "un", "una", "es", "en", "por", "para", "con", "que", "fue", "han", "sus", "al", "se", "según", "como", "más", "datos"},
    }
    _DIACRITICS = {"de": "äöüß", "fr": "éèêëàâçîïôûù", "es": "ñáíóú¿¡"}
    _NAMES = {"en": "English", "de": "German", "fr": "French", "es": "Spanish", "ru": "Russian", "zh": "Chinese", "hi": "Hindi", "te": "Telugu"}

    @classmethod
    def detect_and_normalize_language(cls, text: str) -> Dict[str, Any]:
        """Lightweight local language identification (no external calls, no new dependency).

        1. Script detection for Chinese (Han), Russian (Cyrillic), Hindi (Devanagari), Telugu.
        2. For Latin-script text: stop-word hit counts for EN/DE/FR/ES plus language-specific
           diacritics. The language with the highest score wins; English is the default.
        Also reports whether the local NER / sentiment models genuinely support that language.
        """
        def result(lang: str, conf: float, method: str) -> Dict[str, Any]:
            return {
                "lang": lang,
                "name": cls._NAMES.get(lang, lang),
                "confidence": round(conf, 2),
                "method": method,
                "ner_supported": lang in cls.NER_LANGS,
                "sentiment_supported": lang in cls.SENTIMENT_LANGS,
            }

        scripts = {
            "zh": len(re.findall(r"[\u4e00-\u9fff]", text)),
            "ru": len(re.findall(r"[\u0400-\u04FF]", text)),
            "hi": len(re.findall(r"[\u0900-\u097F]", text)),
            "te": len(re.findall(r"[\u0C00-\u0C7F]", text)),
        }
        letters = max(1, len(re.findall(r"[^\W\d_]", text)))
        lang, count = max(scripts.items(), key=lambda kv: kv[1])
        if count >= 3 and count / letters > 0.3:
            return result(lang, min(0.99, 0.7 + count / letters * 0.3), "unicode_script")

        tokens = re.findall(r"[a-zà-ÿß]+", text.lower())
        if not tokens:
            return result("en", 0.5, "default")
        scores: Dict[str, float] = {}
        for lg, words in cls._STOPWORDS.items():
            scores[lg] = sum(1 for t in tokens if t in words)
            scores[lg] += 0.5 * sum(text.lower().count(ch) for ch in cls._DIACRITICS.get(lg, ""))
        best = max(scores, key=lambda k: scores[k])
        ranked = sorted(scores.values(), reverse=True)
        if ranked[0] < 1:
            return result("en", 0.5, "default")
        margin = (ranked[0] - ranked[1]) / ranked[0] if ranked[0] else 0.0
        return result(best, 0.6 + 0.39 * margin, "stopword_diacritic_scores")

    @classmethod
    def translate_to_english_free(cls, text: str, source_lang: str) -> str:
        translated, _ = cls.translate_to_english_with_provenance(text, source_lang)
        return translated

    @staticmethod
    def translate_to_english_with_provenance(
        text: str,
        source_lang: str,
        local_translator: Optional[Any] = None,
        allow_external: Optional[bool] = None,
    ) -> Tuple[str, str]:
        """Translate to English with an explicit privacy-preserving order:

        1. ``local_translator`` (the local Qwen2.5-0.5B model, text stays on this machine);
        2. MyMemory public API, ONLY when ``ENABLE_EXTERNAL_TRANSLATION=true`` (sends text to a third party);
        3. offline domain-glossary gloss (clearly labelled).
        """
        if source_lang == "en":
            return text, "native_english"

        import json
        import urllib.parse
        import urllib.request

        from backend.app.config import settings as _settings

        sample_text = text[:800].strip()
        if local_translator is not None:
            try:
                translated = (local_translator(sample_text, source_lang) or "").strip()
                if translated:
                    return translated, "local_qwen_translation"
            except Exception:
                pass

        external_ok = _settings.ENABLE_EXTERNAL_TRANSLATION if allow_external is None else allow_external
        if external_ok:
            try:
                encoded_text = urllib.parse.quote(sample_text)
                url = f"https://api.mymemory.translated.net/get?q={encoded_text}&langpair={source_lang}|en"
                req = urllib.request.Request(url, headers={"User-Agent": "CyberBiasLens/2.0"})
                with urllib.request.urlopen(req, timeout=4.0) as resp:
                    data = json.loads(resp.read().decode())
                    translated = data.get("responseData", {}).get("translatedText", "")
                    if translated and "MYMEMORY WARNING" not in translated.upper():
                        return translated, "mymemory_public_api_external"
            except Exception:
                pass

        glossary = {
            "zh": {
                "网络攻击": "cyber attack", "黑客": "hacker", "勒索软件": "ransomware", "漏洞": "vulnerability",
                "国家安全": "national security", "情报机构": "intelligence agency", "国防预算": "defense budget",
                "恶意软件": "malware", "数据泄露": "data leak", "钓鱼": "phishing", "指控": "allegation"
            },
            "ru": {
                "кибератака": "cyber attack", "хакер": "hacker", "вымогатель": "ransomware", "уязвимость": "vulnerability",
                "энергосеть": "power grid", "сбои": "failures", "износ": "equipment wear", "диспетчер": "dispatcher",
                "вредоносное ПО": "malware", "шпионаж": "espionage"
            },
            "es": {
                "ataque cibernético": "cyber attack", "secuestro de datos": "ransomware", "vulnerabilidad": "vulnerability",
                "infraestructura crítica": "critical infrastructure", "operación normal": "normal operation",
                "fuga de datos": "data leak", "denegación de servicio": "denial of service"
            },
            "fr": {
                "cyberattaque": "cyber attack", "rançongiciel": "ransomware", "vulnérabilité": "vulnerability",
                "hameçonnage": "phishing", "logiciel malveillant": "malware", "fuite de données": "data leak",
                "pirates": "hackers", "hôpital": "hospital", "banque": "bank",
            },
            "de": {
                "cyberangriff": "cyber attack", "erpressungstrojaner": "ransomware", "sicherheitslücke": "vulnerability",
                "spionage": "espionage", "kritische infrastruktur": "critical infrastructure"
            },
            "hi": {
                "साइबर हमला": "cyber attack", "हैक": "hack", "डेटा": "data", "सुरक्षा": "security"
            }
        }

        trans_text = sample_text
        lang_dict = glossary.get(source_lang, {})
        for foreign_term, en_term in lang_dict.items():
            trans_text = trans_text.replace(foreign_term, f" [{en_term}] ")

        return f"[Glossary-assisted from {source_lang.upper()}]: {trans_text}", "offline_lexicon_fallback"

    @classmethod
    async def fetch_rss_feed(cls, feed_url: Optional[str] = None, max_items: int = 10) -> List[Dict[str, Any]]:
        """Fetches and parses an RSS or Atom feed without synthetic fallback items."""
        import xml.etree.ElementTree as ET

        target_url = feed_url or "https://www.bleepingcomputer.com/feed/"
        _, response_body, _ = await cls._fetch_bytes(target_url, cls.RSS_CONTENT_TYPES)

        try:
            root = ET.fromstring(response_body)
        except ET.ParseError as exc:
            raise IngestionError("The remote feed is not valid XML.") from exc

        channel = root.find("channel")
        entries = channel.findall("item") if channel is not None else []
        if not entries:
            entries = [element for element in root.iter() if element.tag.rsplit("}", 1)[-1] == "entry"]

        items = []
        for entry in entries[:max_items]:
            title = (entry.findtext("title") or "").strip()
            link = (entry.findtext("link") or "").strip()
            if not link:
                link_element = next(
                    (element for element in entry if element.tag.rsplit("}", 1)[-1] == "link" and element.get("href")),
                    None,
                )
                link = link_element.get("href", "").strip() if link_element is not None else ""
            summary = (
                entry.findtext("description")
                or entry.findtext("summary")
                or entry.findtext("content")
                or ""
            ).strip()
            publication_date = (
                entry.findtext("pubDate")
                or entry.findtext("published")
                or entry.findtext("updated")
                or ""
            ).strip()
            if not title or not link:
                continue
            domain = cls.normalize_domain(link)
            items.append({
                "title": title,
                "url": link,
                "source": cls.get_source_name_from_domain(domain),
                "source_domain": domain,
                "summary": summary[:800],
                "publication_date": publication_date,
            })

        if not items:
            raise IngestionError("The remote feed did not contain usable items.")
        return items

