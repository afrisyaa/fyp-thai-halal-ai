"""Thai -> English translation for ingredient text.

Order: local cache -> Typhoon chat API (Thai-first LLM, free tier, same key as OCR) -> optional fallback (Google).
Safety checks: the answer must keep every INS/E-code number found in the source, otherwise it is rejected and
the fallback is used. The ORIGINAL Thai OCR text is always stored separately so staff can compare.
"""
import logging
import os
import re
import time
from typing import Callable, Optional

import requests

from .cache import JsonCache, text_sha256

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You translate Thai food-packaging ingredient text into English. "
    "Translate faithfully and completely. Keep numbers, percentages, INS and E codes exactly as written, "
    "and never add an INS or E code that is not in the source. "
    "Do not add, remove, merge, explain or guess ingredients. Do not add notes. "
    "Output only the English translation."
)

_RETRY_STATUS = (429, 500, 502, 503, 504)
# "INS"/"E" must not follow another Latin letter ("Date 2025", "proteins 300" are not codes) and the number must
# not continue ("E 20251"). A Thai letter right before "INS" is fine: labels often have no space there.
_CODE_RE = re.compile(r"(?<![a-z])(?:ins|e)\s*-?\s*(\d{3,4})(?!\d)", re.IGNORECASE)


class _Retryable(Exception):
    pass


def _codes(text: str) -> set:
    return {m.group(1) for m in _CODE_RE.finditer(text)}


def missing_codes(source: str, translated: str) -> list:
    """INS/E code numbers found in the source but not in the translation (sorted)."""
    return sorted(_codes(source) - _codes(translated))


def added_codes(source: str, translated: str) -> list:
    """INS/E code numbers the translator INVENTED (seen: 'preservatives (E202, E211, E218)' on a label with none)."""
    return sorted(_codes(translated) - _codes(source))


def codes_preserved(source: str, translated: str) -> bool:
    """The translation has exactly the INS/E code numbers of the source: none dropped, none invented."""
    return not missing_codes(source, translated) and not added_codes(source, translated)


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


def code_hint(missing: list, added: list = ()) -> str:
    parts = []
    if missing:
        parts.append("The source contains these INS/E code numbers, and every one must appear in your translation "
                     f"exactly as INS followed by the number: {', '.join(missing)}.")
    if added:
        parts.append(f"These codes are NOT in the source; do not write them: {', '.join(added)}.")
    return " ".join(parts)


def strip_codes(text: str, numbers: list) -> str:
    """Delete the given INS/E codes; an empty '()' left behind is removed too."""
    out = _CODE_RE.sub(lambda m: "" if m.group(1) in numbers else m.group(0), text)
    out = re.sub(r"\(\s*(?:,\s*)*\)", "", out)
    return re.sub(r"\s+([,.])", r"\1", re.sub(r"(?:,\s*){2,}", ", ", out)).strip()


def _code_problem(source: str, translated: str) -> Optional[str]:
    missing, added = missing_codes(source, translated), added_codes(source, translated)
    if not missing and not added:
        return None
    return "; ".join(p for p in (f"dropped INS/E code(s) {', '.join(missing)}" if missing else "",
                                 f"invented INS/E code(s) {', '.join(added)}" if added else "") if p)


class Translator:
    """primary(text, hint=None) -> English; fallback(text) -> English."""
    def __init__(self, primary: Callable[..., str], fallback: Optional[Callable[[str], str]] = None,
                 cache_path: Optional[str] = None):
        self.primary, self.fallback = primary, fallback
        self.cache = JsonCache(cache_path)

    def __call__(self, text: str) -> str:
        key = text_sha256(text)
        cached = self.cache.get(key)
        if cached and codes_preserved(text, cached):     # translations cached before this check are re-checked
            return cached
        problem = None
        try:
            out = self.primary(text)
            if not codes_preserved(text, out):
                # one more try, naming the dropped / invented codes, before giving up on the primary translator
                out = self.primary(text, hint=code_hint(missing_codes(text, out), added_codes(text, out)))
            if not missing_codes(text, out) and added_codes(text, out):
                # only invented codes left: remove them rather than fail over to the rate-limited Google
                logger.warning("Removed invented INS/E code(s) %s from translation", added_codes(text, out))
                out = strip_codes(out, added_codes(text, out))
            problem = _code_problem(text, out)
            if problem is None:
                self.cache.set(key, out)
                return out
            problem = f"translation {problem}"
        except Exception as exc:
            problem = f"{type(exc).__name__}: {exc}"
        logger.warning("Primary translator unusable (%s)", problem)
        if self.fallback is None:
            raise RuntimeError(f"Translation failed: {problem}")
        out = self.fallback(text)
        self.cache.set(key, out)
        return out


def build_translator(settings, fallback: Optional[Callable[[str], str]] = None) -> Translator:
    api_key = os.getenv("TYPHOON_OCR_API_KEY", "")

    def primary(text: str, hint: Optional[str] = None) -> str:
        if not api_key:
            raise RuntimeError("TYPHOON_OCR_API_KEY is not set")
        return typhoon_translate(text, api_key=api_key, base_url=settings.typhoon_base_url,
                                 model=settings.typhoon_text_model, timeout=settings.translation_timeout, hint=hint)

    return Translator(primary, fallback, settings.translation_cache_path)
