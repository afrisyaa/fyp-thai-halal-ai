"""Thai -> English translation for ingredient text.

Order: local cache -> Typhoon chat API (Thai-first LLM, free tier, same key as OCR) -> optional fallback (Google).
Safety checks: the answer must keep every INS/E-code number found in the source, otherwise it is rejected and
the fallback is used. The ORIGINAL Thai OCR text is always stored separately so staff can compare.
"""
import hashlib
import json
import logging
import os
import re
import time
from pathlib import Path
from typing import Callable, Optional

import requests

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You translate Thai food-packaging ingredient text into English. "
    "Translate faithfully and completely. Keep numbers, percentages, INS and E codes exactly as written. "
    "Do not add, remove, merge, explain or guess ingredients. Do not add notes. "
    "Output only the English translation."
)

_RETRY_STATUS = (429, 500, 502, 503, 504)
# "INS"/"E" must not follow another Latin letter ("Date 2025", "proteins 300" are not codes) and the number must
# not continue ("E 20251"). A Thai letter right before "INS" is fine: labels often have no space there.
_CODE_RE = re.compile(r"(?<![a-z])(?:ins|e)\s*-?\s*(\d{3,4})(?!\d)", re.IGNORECASE)


class _Retryable(Exception):
    pass


def missing_codes(source: str, translated: str) -> list:
    """INS/E code numbers found in the source but not in the translation (sorted)."""
    wanted = {m.group(1) for m in _CODE_RE.finditer(source)}
    found = {m.group(1) for m in _CODE_RE.finditer(translated)}
    return sorted(wanted - found)


def codes_preserved(source: str, translated: str) -> bool:
    """Every INS/E code number in the source must still appear in the translation."""
    return not missing_codes(source, translated)


def typhoon_translate(text: str, *, api_key: str, base_url: str, model: str, timeout: float = 60,
                      post: Optional[Callable] = None, sleep: Callable = time.sleep, max_attempts: int = 3,
                      hint: Optional[str] = None) -> str:
    post = post or requests.post
    url = f"{base_url.rstrip('/')}/chat/completions"
    system = SYSTEM_PROMPT + (f" {hint}" if hint else "")
    payload = {"model": model, "temperature": 0, "max_tokens": 2048,
               "messages": [{"role": "system", "content": system}, {"role": "user", "content": text}]}
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    last: Optional[Exception] = None
    for attempt in range(1, max_attempts + 1):
        try:
            resp = post(url, headers=headers, json=payload, timeout=timeout)
            if resp.status_code in _RETRY_STATUS:
                raise _Retryable(f"HTTP {resp.status_code}")
            resp.raise_for_status()                       # 401/400/404 etc. are NOT retried
            out = (resp.json()["choices"][0]["message"]["content"] or "").strip()
            if not out:
                raise ValueError("Typhoon returned an empty translation")
            return out
        except (_Retryable, requests.ConnectionError, requests.Timeout) as exc:
            last = exc
            if attempt < max_attempts:
                sleep(2 * attempt)
    raise RuntimeError(f"Typhoon translation failed after {max_attempts} attempts: {last}")


def code_hint(missing: list) -> str:
    return ("The source contains these INS/E code numbers, and every one must appear in your translation "
            f"exactly as INS followed by the number: {', '.join(missing)}.")


class Translator:
    """primary(text, hint=None) -> English; fallback(text) -> English."""
    def __init__(self, primary: Callable[..., str], fallback: Optional[Callable[[str], str]] = None,
                 cache_path: Optional[str] = None):
        self.primary, self.fallback = primary, fallback
        self.cache_path = Path(cache_path) if cache_path else None

    # --- tiny JSON cache so repeated runs on the same label cost nothing ---
    @staticmethod
    def _key(text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def _cache_read(self) -> dict:
        try:
            return json.loads(self.cache_path.read_text(encoding="utf-8")) if self.cache_path else {}
        except (OSError, ValueError):
            return {}

    def _cache_write(self, key: str, value: str) -> None:
        if not self.cache_path:
            return
        try:
            data = self._cache_read()
            data[key] = value
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.cache_path.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            tmp.replace(self.cache_path)
        except OSError:
            logger.warning("Could not write translation cache", exc_info=True)

    def __call__(self, text: str) -> str:
        key = self._key(text)
        cached = self._cache_read().get(key)
        if cached:
            return cached
        problem = None
        try:
            out = self.primary(text)
            missing = missing_codes(text, out)
            if missing:
                # one more try, naming the codes it dropped, before giving up on the primary translator
                out = self.primary(text, hint=code_hint(missing))
                missing = missing_codes(text, out)
            if not missing:
                self._cache_write(key, out)
                return out
            problem = f"translation dropped INS/E code(s) {', '.join(missing)}"
        except Exception as exc:
            problem = f"{type(exc).__name__}: {exc}"
        logger.warning("Primary translator unusable (%s)", problem)
        if self.fallback is None:
            raise RuntimeError(f"Translation failed: {problem}")
        out = self.fallback(text)
        self._cache_write(key, out)
        return out


def build_translator(settings, fallback: Optional[Callable[[str], str]] = None) -> Translator:
    api_key = os.getenv("TYPHOON_OCR_API_KEY", "")

    def primary(text: str, hint: Optional[str] = None) -> str:
        if not api_key:
            raise RuntimeError("TYPHOON_OCR_API_KEY is not set")
        return typhoon_translate(text, api_key=api_key, base_url=settings.typhoon_base_url,
                                 model=settings.typhoon_text_model, timeout=settings.translation_timeout, hint=hint)

    return Translator(primary, fallback, settings.translation_cache_path)
