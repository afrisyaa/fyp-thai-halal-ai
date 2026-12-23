"""Thai display text for ingredient names and the halal officer's note (Thai distributor pages), and English
display text for Thai product names (halal officer pages).

This is for reading only: the halal check always uses the English names, and the page keeps showing the English
next to the Thai. Common names come from our own dictionary (reference/ingredient_th.csv), only the rest goes to the
LLM. INS/E codes are never sent. A line that comes back wrong is left out, so the page
shows the English for it.
"""
import csv
import logging
import re
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional

from .recommendation_th import default_models, numbers, thai_problem

logger = logging.getLogger(__name__)

INGREDIENT_PROMPT = (
    "You translate food ingredient names from English into the Thai words used on Thai food labels.\n"
    "The user sends numbered lines. Reply with exactly the same numbered lines in Thai, nothing else.\n"
    "Translate faithfully: do not add, remove, merge or explain ingredients, and never leave out words about an "
    "animal or alcohol source. Keep every number and INS/E code exactly as written, with Arabic digits."
)
NOTE_PROMPT = (
    "You translate a halal officer's note about a food product from English into clear, polite Thai for the "
    "distributor. The user sends 1 numbered line. Reply with the same numbered line in Thai, nothing else.\n"
    "Translate faithfully and keep the decision exactly: never turn 'non-halal' into 'halal' or the reverse. "
    "Use halal = ฮาลาล, non-halal = ไม่ฮาลาล, doubtful = น่าสงสัย, "
    "approved = อนุมัติ (never use รับรอง for approved), monosodium glutamate = โมโนโซเดียมกลูตาเมต. "
    "Keep numbers and INS/E codes exactly as written, with Arabic digits. Do not add advice."
)

NAME_PROMPT = (
    "You translate Thai food product names into short English product names for a halal officer.\n"
    "The user sends numbered lines. Reply with exactly the same numbered lines in English, nothing else.\n"
    "Translate what the food is. For a brand name, use its usual English spelling (มาม่า = Mama) and do not "
    "translate its meaning. Never leave out words about an animal or alcohol (หมู = pork). "
    "Keep numbers exactly, with Arabic digits. Do not add words that are not in the name, such as halal."
)

_LINE_RE = re.compile(r"^\s*(\d+)[.)]\s*(.+)$")
_CODE_ONLY_RE = re.compile(r"^(?:ins|e)?[\s\d.\-]*[a-z]?$", re.IGNORECASE)
_THAI_RE = re.compile("[\u0e00-\u0e7f]")
_NEGATIVE_EN = re.compile(r"\b(?:non|not|no|never|haram|cannot|can't|isn't|don't)\b", re.IGNORECASE)
_NEGATIVE_TH = re.compile("ไม่|มิ|ห้าม|ฮารอม|หะรอม|ฮาราม")

# Words the officer must never lose in an English product name (one model wrote "squid" for seaweed)
_MUST_KEEP = [(re.compile(th), re.compile(en, re.IGNORECASE)) for th, en in (
    ("หมู(?!่)", "pork|ham|bacon|lard|pig"), ("สาหร่าย", "seaweed|nori|algae|laver"),
    ("ปลาหมึก", "squid|cuttlefish|octopus"), ("กุ้ง", "shrimp|prawn"), ("เบียร์", "beer"), ("ไวน์", "wine"),
)]


@lru_cache(maxsize=1)
def dictionary() -> Dict[str, str]:
    """English -> Thai names we fixed ourselves. Add a row to the CSV to change how a name is shown."""
    path = Path(__file__).resolve().parent.parent / "reference" / "ingredient_th.csv"
    with open(path, encoding="utf-8-sig", newline="") as f:
        return {row["english"].strip().lower(): row["thai"].strip() for row in csv.DictReader(f)}


def _good(source: str, thai: str) -> bool:
    return thai_problem(source, thai) is None


def _good_english(source: str, english: str) -> bool:
    return (bool(re.search("[A-Za-z]", english)) and not _THAI_RE.search(english)
            and numbers(source) == numbers(english)
            and all(en.search(english) for th, en in _MUST_KEEP if th.search(source)))


def translate_lines(lines: List[str], prompt: str, models, good_line=_good) -> Dict[int, str]:
    """{position: translation}. Uses the first model that gives at least one usable line."""
    request = "\n".join(f"{i}. {line}" for i, line in enumerate(lines, 1))
    for name, model in models:
        try:
            answer = model(request, prompt)
        except Exception as exc:                 # model down, timeout...
            logger.warning("Translation rejected (%s: %s: %s)", name, type(exc).__name__, exc)
            continue
        found = {int(m.group(1)): m.group(2).strip() for m in map(_LINE_RE.match, answer.splitlines()) if m}
        if sorted(found) != list(range(1, len(lines) + 1)):
            logger.warning("Translation rejected (%s: lines do not match)", name)
            continue
        good = {i - 1: th for i, th in found.items() if good_line(lines[i - 1], th)}
        if good:
            return good
        logger.warning("Translation rejected (%s: no usable line)", name)
    return {}


def translate_ingredients(names: List[str], models) -> Dict[str, str]:
    unique = [n for n in dict.fromkeys(" ".join(n.split()) for n in names)
              if n and not _CODE_ONLY_RE.match(n) and not _THAI_RE.search(n)]
    out = {n: dictionary()[n.lower()] for n in unique if n.lower() in dictionary()}
    todo = [n for n in unique if n not in out]
    if todo:
        out.update({todo[i]: th for i, th in translate_lines(todo, INGREDIENT_PROMPT, models).items()})
    return out


def translate_note(note: str, models) -> Optional[str]:
    text = " ".join(note.split())
    if not text or _THAI_RE.search(text):
        return None
    for model in models:                         # one at a time, so a changed meaning moves on to the next model
        thai = translate_lines([text], NOTE_PROMPT, [model]).get(0)
        if thai and bool(_NEGATIVE_EN.search(text)) and not _NEGATIVE_TH.search(thai):
            logger.warning("Thai note rejected (%s: the 'not' is missing)", model[0])
            continue
        if thai:
            return thai
    return None


def translate_product(names: List[str], note: str, settings, models=None) -> Dict[str, object]:
    models = default_models(settings) if models is None else models
    with ThreadPoolExecutor(2) as pool:          # two short calls at the same time
        ingredients, thai_note = pool.submit(translate_ingredients, names, models), pool.submit(translate_note, note, models)
        return {"ingredients": ingredients.result(), "note": thai_note.result()}


def translate_names(names: List[str], settings, models=None) -> Dict[str, str]:
    """{Thai product name: English}. Names without Thai letters are skipped."""
    models = default_models(settings) if models is None else models
    todo = [n for n in dict.fromkeys(names) if _THAI_RE.search(n)]
    if not todo:
        return {}
    lines = [" ".join(n.split()) for n in todo]
    return {todo[i]: en for i, en in translate_lines(lines, NAME_PROMPT, models, _good_english).items()}


def english_name(name: str, settings, models=None) -> str:
    """The name to use for the category and the recommendation (both work in English). Falls back to the original."""
    return translate_names([name], settings, models).get(name, name)
