"""Find the ingredient list inside the raw Typhoon OCR text of a whole label (Thai, before translation).

Built from the patterns seen in the 15 evaluation labels:
  * the list starts at a heading: ส่วนประกอบ(ที่)สำคัญ(โดยประมาณ) / ส่วนผสม(หลัก) / Ingredients
  * it ends at the next section: allergen info, storage advice, nutrition panel, manufacturer, expiry, a figure
  * Typhoon writes tables as <table> HTML and describes logos inside <figure> tags
  * Typhoon sometimes gets stuck repeating the same phrase thousands of times
No heading found -> the whole text is used, exactly as before this module existed.
Safety net: haram terms / E-codes that appear OUTSIDE the cut section are still reported, so a wrong cut can
never hide them.
"""
import logging
import re
from typing import List, NamedTuple

from .reference import _norm
from .status import NON_HALAL
from .translation import _CODE_RE

logger = logging.getLogger(__name__)

# marks safety-net items so the classifier caps them at Doubtful (context unknown: "may contain", "no pork"...)
OUTSIDE_TAG = "(outside ingredient list)"
# added when no ingredient heading is found, so the product can't be Halal without a visible ingredient list
NO_INGREDIENT_LIST = "(ingredient list not found on label)"

_START_RE = re.compile(
    r"ส่วนประกอบ(?:ที่)?(?:สำคัญ)?(?:โดยประมาณ)?"
    r"|ส่วนผสม(?:หลัก|ที่สำคัญ)?(?!\s*\d+\s*อย่าง)"      # "ส่วนผสม 7 อย่าง" = "7 ingredients" marketing line
    r"|(?:main\s+|key\s+)?ingredients?",
    re.IGNORECASE)

_END_RE = re.compile(
    r"ข้อมูลสำหรับผู้แพ้|ข้อแนะนำ|วิธีเก็บ|เก็บรักษา|ข้อมูลโภชนาการ|คุณค่าทางโภชนาการ"
    r"|ผลิตโดย(?!ใช้)|ผลิตและจำหน่าย|จัดจำหน่ายโดย|นำเข้าโดย|ผู้ผลิต|ผู้นำเข้า|วันหมดอายุ|ควรบริโภคก่อน|<figure"
    r"|information\s+for\s+food\s+allerg|allergen|nutrition|storage|manufactured\s+by|produced\s+by"
    r"|distributed\s+by|best\s+before",
    re.IGNORECASE)

# Thai words for haram items in reference/ingredient_reference.csv. "หมู" but not "หมู่" (= group).
THAI_HARAM_TERMS = {
    r"น้ำมันหมู|มันหมู": "lard",
    r"หมู(?![่้])": "pork",
    r"เบคอน": "bacon",
    r"ไวน์": "wine",
    r"เบียร์": "beer",
    r"เหล้า|สุรา": "liquor",
    r"วิสกี้": "whisky",
    r"บรั่นดี": "brandy",
}

# nutrition panels say "วิตามิน E 260 มก." (vitamin E, 260 mg): that is not code E260
_VITAMIN_E_RE = re.compile(r"(?:วิตามิน|vitamin)\s*$", re.IGNORECASE)

_REPEAT_RE =re.compile(r"(\S.{7,119}?)\1{3,}", re.DOTALL)     # a phrase of 8+ chars repeated 4+ times


class Extraction(NamedTuple):
    text: str          # what should be translated: the section, or the whole cleaned label if no heading
    found: bool        # True when an ingredient heading was found
    repeated: bool     # True when an OCR repetition loop was collapsed


def normalize_ocr(raw: str) -> str:
    """Keep table cells apart (they used to be glued into one 'ingredient') and drop logo descriptions."""
    text = re.sub(r"<figure>.*?</figure>", " ", raw, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"</t[dh]>", ", ", text, flags=re.IGNORECASE)
    return re.sub(r"</tr>", "\n", text, flags=re.IGNORECASE)


def collapse_repeats(text: str):
    """'a, b, a, b, a, b, a, b' -> 'a, b, ' (Typhoon OCR loop). Returns (text, changed)."""
    out = _REPEAT_RE.sub(r"\1", text)
    return out, out != text


def extract_ingredient_section(raw: str) -> Extraction:
    text, repeated = collapse_repeats(normalize_ocr(raw))
    if repeated:
        logger.warning("OCR text had a repetition loop; repeats were collapsed (consider a clearer photo)")
    start = _START_RE.search(text)
    if start:
        end = _END_RE.search(text, start.end())
        section = text[start.end(): end.start() if end else len(text)]
        if len(re.sub(r"[\W\d_]", "", section)) >= 2:     # heading followed by real words, not just ':'
            # inside the list, each line / "*" bullet is its own item; clean_text would otherwise glue them
            # together ("partially skimmed milk skimmed milk powder lactobacillus ...")
            section = re.sub(r"\s*\n\s*(?:[*•\-]\s+)?", ", ", section.strip(" :\n"))
            return Extraction(re.sub(r"^[*•\-]\s+", "", section), True, repeated)
    return Extraction(text, False, repeated)


def safety_scan(full_text: str, section: str, rules) -> List[str]:
    """Haram terms and E/INS codes in the part of the label that was cut away, tagged OUTSIDE_TAG."""
    outside = normalize_ocr(full_text).replace(section, " ")
    found = []
    for pattern, term in THAI_HARAM_TERMS.items():
        if re.search(pattern, outside):
            found.append(term)
    english = _norm(outside)
    found += [r.term for r in rules if r.status == NON_HALAL and r.pattern.search(english)]
    in_section = {m.group(1) for m in _CODE_RE.finditer(section)}
    found += [f"INS {m.group(1)}" for m in _CODE_RE.finditer(outside)
              if m.group(1) not in in_section and not _VITAMIN_E_RE.search(outside[: m.start()])]
    return [f"{item} {OUTSIDE_TAG}" for item in dict.fromkeys(found)]
