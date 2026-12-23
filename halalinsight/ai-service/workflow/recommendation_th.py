"""Thai version of a finished recommendation, for the Thai distributor pages.

Only the four written parts go to the LLM. The headings, the suitability line and the halal disclaimer come from a
fixed list, so their meaning can never change. Every number must be the same after translation, otherwise the answer
is rejected and the page keeps the English text.
"""
import logging
import os
import re
from typing import Callable, List, Optional, Tuple

import requests

from .recommendation import DISCLAIMER

logger = logging.getLogger(__name__)

HEADINGS = {
    "Halal screening status": "ผลการคัดกรองฮาลาล",
    "Market opportunity analysis": "การวิเคราะห์โอกาสทางการตลาด",
    "Business recommendation": "คำแนะนำทางธุรกิจ",
    "Suggested market strategy": "กลยุทธ์การตลาดที่แนะนำ",
}
SUITABILITY_HEADING = ("Suitability for Malaysian halal market", "ความเหมาะสมกับตลาดฮาลาลมาเลเซีย")
SUITABILITY = {
    "Suitable": "เหมาะสม",
    "Conditionally suitable": "เหมาะสมแบบมีเงื่อนไข",
    "Not recommended": "ไม่แนะนำ",
}
DISCLAIMER_TH = ("ผลลัพธ์นี้ใช้เพื่อช่วยในการตัดสินใจเท่านั้น ไม่ใช่การรับรองฮาลาลอย่างเป็นทางการ "
                 "และไม่สามารถใช้แทนคำตัดสินของหน่วยงานฮาลาลที่ได้รับอนุญาต")

SYSTEM_PROMPT = (
    "You translate short business advice from English into natural, polite Thai for a Thai food distributor.\n"
    "The user sends 4 numbered lines. Reply with exactly the same 4 numbered lines in Thai, nothing else.\n"
    "Translate faithfully. Do not add, remove or change any meaning. Keep every number exactly as written, "
    "with Arabic digits, and do not add new numbers. Keep RM, JAKIM, AI and Google Trends as they are.\n"
    "Use these terms: halal = ฮาลาล, doubtful = น่าสงสัย, screening = การคัดกรอง, "
    "halal certification = การรับรองฮาลาล, approved = อนุมัติ (never use รับรอง for approved), marketability = ศักยภาพทางการตลาด, competition score = คะแนนการแข่งขัน, "
    "crowded market = ตลาดที่มีการแข่งขันสูง, sentiment = ความรู้สึกของลูกค้า, "
    "fresh = สดใหม่, sweet = หวาน, delicious = อร่อย (never use เผ็ด, it means spicy)."
)

_LINE_RE = re.compile(r"^\s*(\d)[.)]\s*(.+)$")
_NUMBER_RE = re.compile(r"\d+(?:\.\d+)?")

# anything that is not Latin, Thai or normal punctuation: Typhoon once mixed Arabic letters into a Thai word
_ODD_LETTER_RE = re.compile("[^\u0000-\u024f\u0e00-\u0e7f\u2000-\u22ff]")


def thai_problem(english: str, thai: str) -> Optional[str]:
    """Why a Thai line must not be shown, or None when it is fine."""
    if numbers(english) != numbers(thai):
        return f"numbers changed: {numbers(english)} -> {numbers(thai)}"
    if not re.search("[\u0e00-\u0e7f]", thai):
        return "not translated"
    if _ODD_LETTER_RE.search(thai):
        return "broken letters"
    if "รับรอง" in thai and "certif" not in english.lower():
        return "says 'certified' but the English does not"
    if "เผ็ด" in thai and not re.search(r"spic|chil|pepper|\bhot\b", english, re.I):
        return "says 'spicy' but the English does not"      # Typhoon wrote this for "fresh, sweet, delicious"
    return None


def numbers(text: str) -> List[str]:
    return sorted(set(_NUMBER_RE.findall(text)))


def split_recommendation(text: str) -> Tuple[List[str], str]:
    """Undo format_recommendation(): the four written parts and the suitability."""
    parts, rest = [], text.replace("\r\n", "\n")
    names = list(HEADINGS) + [SUITABILITY_HEADING[0]]
    for i, name in enumerate(names, 1):
        end = rf"\n{i + 1}\. {re.escape(names[i])}: " if i < len(names) else r"\n\s*\n"
        m = re.search(rf"(?:^|\n){i}\. {re.escape(name)}: (.*?)(?={end})", rest, re.S)
        if not m:
            raise ValueError(f"Recommendation has no '{name}' part")
        parts.append(" ".join(m.group(1).split()))
    if DISCLAIMER not in rest or parts[-1] not in SUITABILITY:
        raise ValueError("Unknown recommendation format")
    return parts[:4], parts[4]


def check_lines(source: List[str], answer: str) -> List[str]:
    lines = [m.group(2).strip() for m in map(_LINE_RE.match, answer.splitlines()) if m]
    if len(lines) != len(source):
        raise ValueError(f"Expected {len(source)} lines, got {len(lines)}")
    for en, th in zip(source, lines):
        problem = thai_problem(en, th)
        if problem:
            raise ValueError(problem)
    return lines


def chat(base_url: str, model: str, api_key: str, user: str, timeout: float, system: str = SYSTEM_PROMPT,
         temperature: float = 0) -> str:
    resp = requests.post(f"{base_url.rstrip('/')}/chat/completions", timeout=timeout,
                         headers={"Authorization": f"Bearer {api_key}"},
                         json={"model": model, "temperature": temperature,
                               "messages": [{"role": "system", "content": system},
                                            {"role": "user", "content": user}]})
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"] or ""


def default_models(settings) -> List[Tuple[str, Callable[..., str]]]:
    """Typhoon only: it is a Thai model, so it does everything that involves Thai (Groq only writes the English
    recommendation). It is listed twice, so a failed or rejected answer gets one more try."""
    key = os.getenv("TYPHOON_OCR_API_KEY", "").strip()
    if not key:
        return []

    def typhoon(temperature: float) -> Callable[..., str]:
        return lambda text, system=SYSTEM_PROMPT: chat(settings.typhoon_base_url, settings.typhoon_text_model, key,
                                                       text, 45, system, temperature)
    # the second try is a little freer, otherwise it would repeat the same mistake
    return [("typhoon", typhoon(0)), ("typhoon, second try", typhoon(0.4))]


def translate_recommendation(text: str, settings, models=None) -> str:
    source, suitability = split_recommendation(text)
    request = "\n".join(f"{i}. {part}" for i, part in enumerate(source, 1))
    for name, model in (default_models(settings) if models is None else models):
        try:
            lines = check_lines(source, model(request))
        except Exception as exc:        # model down, timeout, changed numbers...
            logger.warning("Thai recommendation rejected (%s: %s: %s)", name, type(exc).__name__, exc)
            continue
        out = [f"{i}. {heading}: {line}" for i, (heading, line) in enumerate(zip(HEADINGS.values(), lines), 1)]
        out.append(f"5. {SUITABILITY_HEADING[1]}: {SUITABILITY[suitability]}")
        return "\n".join(out) + f"\n\n{DISCLAIMER_TH}"
    raise RuntimeError("No model could translate the recommendation")
