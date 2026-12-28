"""Thin adapters around YOUR existing modules (ocr_test, halal_svm, category_svm, market_analysis1).
Imports are lazy because halal_svm / category_svm train their SVMs at import time.
"""
import csv
import math
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

from .cache import JsonCache, file_sha256
from .extraction import (NAME_TAG, NO_INGREDIENT_LIST, OUTSIDE_TAG, THAI_TAG, extract_ingredient_section,
                         name_scan, safety_scan, thai_cross_check)
from .reference import load_known_halal, load_rules, match_known_halal, match_reference
from .risk import hard_risk
from .status import DOUBTFUL, HALAL, NON_HALAL, normalize_status
from .translation import build_translator

def lazy(factory):
    """Build the real function on first use. Commands that never reach a stage (pending, review) stay fast,
    and a resumed workflow only loads the models for the stages it still has to run."""
    holder = {}

    def call(*args, **kwargs):
        if "fn" not in holder:
            holder["fn"] = factory()          # not cached if it raises, so the next call retries
        return holder["fn"](*args, **kwargs)
    return call


MARKET_KEYS = ("average_price", "average_rating", "trend_score", "sentiment_score", "demand_score",
               "competition_score", "marketability_score", "marketability_status")


def make_ocr(settings, extract_text=None):
    if extract_text is None:
        from ocr_test import extract_text
    # keyed by the image bytes, so a renamed copy of the same label is still a cache hit
    cache = JsonCache(settings.ocr_cache_path)

    def ocr(image_path: str) -> str:
        p = Path(image_path)
        if not p.is_file():
            raise FileNotFoundError(f"Image not found: {image_path}")
        if p.suffix.lower() not in settings.allowed_image_extensions:
            raise ValueError(f"Unsupported image type: {p.suffix}")
        if p.stat().st_size > settings.max_image_bytes:
            raise ValueError("Image file is too large")
        key = file_sha256(p)
        cached = cache.get(key)
        if cached:
            return cached
        text = extract_text(str(p))
        if text and text.strip():                      # never cache an empty OCR result
            cache.set(key, text)
        return text
    return ocr


def make_text_processor(settings):
    from ocr_test import clean_text, preprocess_ingredients, translate_text

    # Typhoon (Thai-first LLM) first; Google (deep_translator) only as a short backup
    translate = build_translator(settings, fallback=lambda t: translate_text(t, max_attempts=2))
    rules = load_rules(settings.ingredient_reference_path)

    def process(raw_text: str, product_name: str = "") -> Tuple[str, List[str]]:
        # translate only the ingredient list, not the nutrition panel / address / storage text around it
        section = extract_ingredient_section(raw_text)
        translated = translate(clean_text(section.text))
        joined = preprocess_ingredients(translated)           # returns a ", "-joined string
        ingredients = [i.strip() for i in joined.split(",") if i.strip()]
        # safety nets that don't depend on the translation or on OCR finding the list:
        ingredients += thai_cross_check(section.text, ingredients, rules)   # หมู the translation lost
        ingredients += name_scan(product_name, rules)                        # "Pork Burger", "Leo Beer"
        if section.found:
            ingredients += safety_scan(section.outside, section.text, rules)
        else:
            # no ingredient heading: the photo may show only the nutrition table or the front of the pack.
            # Whatever is found is still checked, but the product can never be Halal without a visible list.
            ingredients.append(NO_INGREDIENT_LIST)
        return translated, ingredients
    return process


_ECODE_RE = re.compile(r"^(?:ins|e)\s*-?\s*(\d{3,4}[a-z]?)$")


def is_ecode(ingredient: str) -> bool:
    """True when the whole ingredient is an E/INS code such as 'INS 451', 'e-150d' or 'E1442'."""
    return bool(_ECODE_RE.match(ingredient.strip().lower()))


def _reference_candidates(ingredient: str) -> List[str]:
    """Spelling variants to look up in the E-code table (its exact key format is unknown to me)."""
    base = ingredient.strip().lower()
    cands = [base, base.replace(" ", "")]
    m = _ECODE_RE.match(base)
    if m:
        code = m.group(1)
        cands += [f"e{code}", f"ins {code}", f"ins{code}", code]
    return cands


def load_ecode_names() -> Dict[str, str]:
    """Names of common codes that are NOT in ecodes.csv. A name only: these codes stay Doubtful. The AI review needs
    it, because the LLM guessed wrong names (it called INS 1200 "xanthan gum")."""
    path = Path(__file__).resolve().parent.parent / "reference" / "ecode_names.csv"
    with open(path, encoding="utf-8", newline="") as f:
        return {row["ecode"].lower(): row["name"] for row in csv.DictReader(f)}


def make_classifier(settings):
    """Order of evidence: E-code table -> unknown E/INS code (Doubtful) -> haram/doubtful keywords
    (reference/ingredient_reference.csv) -> known-halal list (reference/known_halal.csv)
    -> meat / animal-origin words (Doubtful) -> SVM.
    The SVM can never reject on its own: an SVM 'haram' becomes Doubtful (staff review).
    Reuses halal_svm.model and halal_svm.ecode_dict but fixes three weaknesses of check_halal():
       1. unseen words give an all-zero TF-IDF vector -> the SVM would answer from its intercept alone;
          such ingredients are now marked Doubtful ("no_known_terms").
       2. 3-class decision_function returns an array; abs(array)[0] was wrong.
       3. labels are normalised so 'haram' can never reach a Halal/Non-Halal/Doubtful ENUM unconverted.
    """
    import halal_svm
    model = halal_svm.model
    tfidf = model.named_steps["tfidf"]
    analyzer = tfidf.build_analyzer()
    vocab = tfidf.vocabulary_
    reference = {str(k).strip().lower(): v for k, v in halal_svm.ecode_dict.items()}
    table = getattr(halal_svm, "ecodes", None)
    ecode_names = {} if table is None or "name" not in table else {
        str(k).strip().lower(): str(v) for k, v in zip(table["ecode"], table["name"])}
    other_names = load_ecode_names()
    threshold = settings.halal_confidence_threshold
    rules = load_rules(settings.ingredient_reference_path)
    known_halal = load_known_halal(settings.known_halal_path)

    def classify_one(ingredient: str) -> Dict[str, Any]:
        if ingredient == NO_INGREDIENT_LIST:
            return {"ingredient": ingredient, "status": DOUBTFUL, "confidence": 0.0, "source": "no_ingredient_list"}
        for tag, prefix in ((OUTSIDE_TAG, "outside_list"), (THAI_TAG, "thai_text"), (NAME_TAG, "product_name")):
            if ingredient.endswith(tag):
                # a safety-net find. Denials such as "no pork" are already skipped when it is found.
                # Thai list text and the product name are evidence: Non-Halal stands. Text OUTSIDE the list is
                # capped at Doubtful: Typhoon OCR has invented text there ("pork pieces 9%" on a milk drink),
                # and a hallucination must not reject a halal product without a staff check.
                base = classify_one(ingredient[: -len(tag)].strip())
                status = DOUBTFUL if tag == OUTSIDE_TAG and base["status"] == NON_HALAL else base["status"]
                return {**base, "ingredient": ingredient, "status": status, "source": f"{prefix}:{base['source']}"}
        for cand in _reference_candidates(ingredient):
            if cand in reference:
                found = {"ingredient": ingredient, "status": normalize_status(reference[cand]),
                         "confidence": 100.0, "source": "reference"}
                return {**found, "ecode_name": ecode_names[cand]} if cand in ecode_names else found
        # decision B: a code missing from ecodes.csv is unknown evidence, never left to the SVM (which said Halal)
        if is_ecode(ingredient):
            found = {"ingredient": ingredient, "status": DOUBTFUL, "confidence": 0.0,
                     "source": "ecode_not_in_reference"}
            name = next((other_names[c] for c in _reference_candidates(ingredient) if c in other_names), None)
            return {**found, "ecode_name": name} if name else found
        rule = match_reference(ingredient, rules)        # keyword reference beats the SVM
        if rule:
            return {"ingredient": ingredient, "status": rule.status, "confidence": 100.0,
                    "source": f"keyword:{rule.term}"}
        known = match_known_halal(ingredient, known_halal)   # only after haram/doubtful keywords had their say
        if known:
            return {"ingredient": ingredient, "status": HALAL, "confidence": 100.0,
                    "source": f"known_halal:{known.term}"}
        animal = hard_risk(ingredient)
        if animal:
            # animal-origin guard: halal slaughter can't be proven from a label, so the SVM may not say Halal
            return {"ingredient": ingredient, "status": DOUBTFUL, "confidence": 100.0,
                    "source": f"risk_term:{animal}"}
        if not any(tok in vocab for tok in analyzer(ingredient)):
            return {"ingredient": ingredient, "status": DOUBTFUL, "confidence": 0.0, "source": "no_known_terms"}
        scores = model.decision_function([ingredient])[0]
        score = abs(float(scores)) if getattr(scores, "ndim", 0) == 0 else float(max(scores))
        confidence = min(abs(score) / 2, 1.0)
        label = normalize_status(model.predict([ingredient])[0])
        if confidence < threshold:
            return {"ingredient": ingredient, "status": DOUBTFUL, "confidence": round(confidence * 100, 2),
                    "source": "svm_low_confidence"}
        if label == NON_HALAL:
            # SVM alone is not proof of haram: it called yeast / potassium citrate / acesulfame K haram at 100%.
            # Only the E-code table or keyword list may reject automatically; this goes to staff instead.
            return {"ingredient": ingredient, "status": DOUBTFUL, "confidence": round(confidence * 100, 2),
                    "source": "svm_haram_unconfirmed"}
        return {"ingredient": ingredient, "status": label, "confidence": round(confidence * 100, 2),
                "source": "svm"}

    return lambda ingredients: [classify_one(i) for i in ingredients]


def make_categorizer():
    import category_svm
    known = set(category_svm.model.named_steps["classifier"].classes_)

    def categorize(product_name: str, ingredients_text: str) -> str:
        # the model was trained on "Product Title + Ingredients", so predict from the same shape
        category = category_svm.detect_category(f"{product_name} {ingredients_text}")
        if not category or category not in known:
            raise ValueError(f"Predicted category is not a known category: {category!r}")
        return str(category)
    return categorize


def make_market_analyzer():
    from market_analysis1 import analyze_market          # patched version: accepts category=

    def analyze(ingredients_text: str, category: str) -> Dict[str, Any]:
        raw = analyze_market(ingredients_text, category=category)
        missing = [k for k in MARKET_KEYS if k not in raw]
        if missing:
            raise ValueError(f"Market analysis missing fields: {missing}")
        out: Dict[str, Any] = {}
        for k in MARKET_KEYS[:-1]:
            v = float(raw[k])
            if math.isnan(v) or math.isinf(v):
                raise ValueError(f"Market metric {k} is not a finite number")
            out[k] = round(v, 2)
        out["marketability_status"] = str(raw["marketability_status"])
        # optional extras for the recommendation prompt (not MySQL columns)
        for k in ("suggested_price_min", "suggested_price_max"):
            if k in raw and math.isfinite(float(raw[k])):
                out[k] = round(float(raw[k]), 2)
        out["top_preferences"] = [str(w) for w in raw.get("top_preferences") or []]
        return out
    return analyze
