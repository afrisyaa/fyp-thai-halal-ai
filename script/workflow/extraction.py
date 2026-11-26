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
    r"(?<!มัน)หมู(?![่้])": "pork",          # not the หมู inside มันหมู / น้ำมันหมู (that is lard)
    r"กุนเชียง(?!ไก่|ปลา)": "pork",          # Chinese sausage: pork unless it says chicken / fish
    r"แฮม": "ham",
    r"เบคอน": "bacon",
    r"ไวน์": "wine",
    r"เบียร์": "beer",
    r"เหล้า|สุรา": "liquor",
    r"วิสกี้": "whisky",
    r"บรั่นดี": "brandy",
    r"สาเก": "sake",
    r"มิริน": "mirin",
    r"แอลกอฮอล์|เอทานอล": "alcohol",        # doubtful in the reference list, not haram
}
# "no pork" / "ไม่มีหมู" / "pork-free": a denial, not an ingredient
_THAI_NEGATION = re.compile(r"(ไม่มี|ไม่ใส่|ไม่ผสม|ไม่ใช้|ปราศจาก)\s*$")
_EN_NEGATION_BEFORE = re.compile(r"(?<![a-z])(no|without|non|free from|free of)\s*$")
_EN_NEGATION_AFTER = re.compile(r"^\s*free(?![a-z])")
# marks Thai haram words that the English translation lost, from inside the ingredient list
THAI_TAG = "(in Thai label text)"
# marks haram words found in the product name the distributor typed
NAME_TAG = "(in product name)"

# nutrition panels say "วิตามิน E 260 มก." (vitamin E, 260 mg): that is not code E260
_VITAMIN_E_RE = re.compile(r"(?:วิตามิน|vitamin)\s*$", re.IGNORECASE)

_REPEAT_RE =re.compile(r"(\S.{7,119}?)\1{3,}", re.DOTALL)     # a phrase of 8+ chars repeated 4+ times


class Extraction(NamedTuple):
    text: str          # what should be translated: the section, or the whole cleaned label if no heading
    found: bool        # True when an ingredient heading was found
    repeated: bool     # True when an OCR repetition loop was collapsed
    outside: str = ""  # the label text before and after the ingredient list (for the safety scan)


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
            outside = text[: start.start()] + "\n" + (text[end.start():] if end else "")
            section = re.sub(r"\s*\n\s*(?:[*•\-]\s+)?", ", ", section.strip(" :\n"))
            return Extraction(re.sub(r"^[*•\-]\s+", "", section), True, repeated, outside)
    return Extraction(text, False, repeated)


def thai_terms(text: str) -> List[str]:
    """English names of the haram terms written in Thai in `text`, skipping denials ("ไม่มีหมู")."""
    found = []
    for pattern, term in THAI_HARAM_TERMS.items():
        if any(not _THAI_NEGATION.search(text[max(0, m.start() - 12): m.start()])
               for m in re.finditer(pattern, text)):
            found.append(term)
    return list(dict.fromkeys(found))


def english_haram_terms(text: str, rules) -> List[str]:
    """Haram keyword-list terms in English `text`, skipping denials ("no pork", "pork-free")."""
    norm = _norm(text)
    return [r.term for r in rules if r.status == NON_HALAL and any(
        not _EN_NEGATION_BEFORE.search(norm[max(0, m.start() - 12): m.start()])
        and not _EN_NEGATION_AFTER.search(norm[m.end(): m.end() + 6])
        for m in r.pattern.finditer(norm))]


def thai_cross_check(section: str, english_ingredients: List[str], rules) -> List[str]:
    """Haram words written in Thai INSIDE the ingredient list that the translation lost (หมู translated as
    something else, or dropped). Independent of the translator, so a bad translation can't hide pork."""
    english = " ".join(english_ingredients)
    norm = _norm(english)
    missing = [t for t in thai_terms(section)
               if not any(r.term == t and r.pattern.search(norm) for r in rules)]
    return [f"{t} {THAI_TAG}" for t in missing]


def name_scan(product_name: str, rules) -> List[str]:
    """Haram words in the product name ("Pork Burger", "Leo Beer", "เบอร์เกอร์หมู"), tagged NAME_TAG.
    Catches a haram product even when OCR misread or invented the ingredient list."""
    if not product_name:
        return []
    found = thai_terms(product_name) + english_haram_terms(product_name, rules)
    return [f"{t} {NAME_TAG}" for t in dict.fromkeys(found)]


def safety_scan(outside: str, section: str, rules) -> List[str]:
    """Haram terms and E/INS codes in the part of the label that was cut away (Extraction.outside),
    tagged OUTSIDE_TAG. `section` is only used to skip E-codes that are already in the ingredient list."""
    found = [t for t in thai_terms(outside) if t != "alcohol"]     # outside the list: haram words only
    found += english_haram_terms(outside, rules)
    in_section = {m.group(1) for m in _CODE_RE.finditer(section)}
    found += [f"INS {m.group(1)}" for m in _CODE_RE.finditer(outside)
              if m.group(1) not in in_section and not _VITAMIN_E_RE.search(outside[: m.start()])]
    return [f"{item} {OUTSIDE_TAG}" for item in dict.fromkeys(found)]
