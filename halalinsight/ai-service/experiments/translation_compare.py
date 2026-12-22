"""Translation experiment (supervisor's request): Typhoon vs OpenThaiGPT, both LLMs, same instruction.

Two local steps around a Colab notebook (translation_compare.ipynb, where OpenThaiGPT runs on a free GPU):

  1. python script\\experiments\\translation_compare.py export
       -> translation_testset.csv  (upload it to Colab)
     Uses only CACHED OCR text, so it makes no Typhoon calls.

  2. (Colab) run the notebook -> download translation_results.csv into the project root

  3. python script\\experiments\\translation_compare.py score
       -> translation_scored.csv + a summary table
     Runs every translation through OUR halal pipeline, to see whether the translator changes the result.

Run both from the project root.
"""
import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "script"))

from workflow.extraction import THAI_HARAM_TERMS, extract_ingredient_section, safety_scan  # noqa: E402
from workflow.translation import _CODE_RE, added_codes, missing_codes  # noqa: E402

TESTSET = ROOT / "translation_testset.csv"
RESULTS = ROOT / "translation_results.csv"
SCORED = ROOT / "translation_scored.csv"
FOLDERS = [ROOT / "dataset" / "thai_ingredient_dataset", ROOT / "dataset" / "off_test"]
# OCR hallucinated a recipe from this unreadable photo (mirrored beer label): not a valid translation test
EXCLUDE = {"8850999141008.jpg"}
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp"}

# English words that show a haram ingredient survived translation
ENGLISH_HARAM = re.compile(r"\b(pork|pig|swine|lard|bacon|ham|beer|wine|liquor|whisky|brandy|rum)s?\b", re.I)
# Latin-script runs on bilingual labels: "แป้งสาลี (Wheat Flour)" -> "Wheat Flour" is the printed English
LATIN_RUN = re.compile(r"[A-Za-z][A-Za-z '’\-&.]*[A-Za-z]")


def split_bilingual(text: str):
    """(thai_only, printed_english). The printed English is used as an approximate reference translation."""
    english, thai = [], text
    for m in LATIN_RUN.finditer(text):
        run = m.group(0).strip()
        if re.fullmatch(r"(?i)(ins|e)", run) or len(run) < 3:      # keep INS codes in the Thai text
            continue
        english.append(run)
        thai = thai.replace(run, " ")
    thai = re.sub(r"\(\s*[/,]*\s*\)", " ", thai)                       # empty brackets left behind
    thai = re.sub(r"\s+", " ", thai).strip(" ,/")
    return thai, ", ".join(english)


def cached_ocr():
    from config import get_settings
    from workflow.cache import JsonCache, file_sha256
    cache = JsonCache(get_settings().ocr_cache_path)
    seen = {}
    for folder in FOLDERS:
        # labelled sub-folders first, so a loose copy of the same photo in the parent folder is skipped
        images = sorted((p for p in folder.rglob("*") if p.suffix.lower() in IMAGE_EXT),
                        key=lambda p: (p.parent == folder, str(p)))
        for img in images:
            digest = file_sha256(img)
            text = cache.get(digest)
            if text and img.name not in EXCLUDE and digest not in seen:
                seen[digest] = img
                yield img, text


def export(_args):
    from ocr_test import clean_text
    from workflow.reference import load_rules
    from config import get_settings
    rules = load_rules(get_settings().ingredient_reference_path)

    rows = []
    for img, raw in cached_ocr():
        section = extract_ingredient_section(raw)
        source = clean_text(section.text)                    # exactly what the pipeline sends to the translator
        thai_only, reference = split_bilingual(source)
        thai_chars = len(re.findall(r"[฀-๿]", thai_only))
        latin_chars = len(re.sub(r"[^A-Za-z]", "", reference))
        # a real bilingual ingredient list: heading found, several English items, and roughly balanced
        # Thai/English (a few brand names like "NUTELLA" on a Thai-only label do not count)
        has_reference = (section.found and len(reference.split(", ")) >= 4 and thai_chars >= 30
                         and 0.3 <= latin_chars / (latin_chars + thai_chars) <= 0.8)
        rows.append({
            "id": f"{img.parent.name}/{img.name}",
            "folder": img.parent.name,
            "section_found": section.found,
            "source": source,
            "thai_haram_terms": "|".join(sorted({t for p, t in THAI_HARAM_TERMS.items() if re.search(p, source)})),
            "codes": "|".join(sorted({m.group(1) for m in _CODE_RE.finditer(source)})),
            "extras": "|".join(safety_scan(section.outside, section.text, rules) if section.found else []),
            "thai_only": thai_only if has_reference else "",
            "reference_en": reference if has_reference else "",
        })
    with open(TESTSET, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    n_ref = sum(1 for r in rows if r["reference_en"])
    n_haram = sum(1 for r in rows if r["thai_haram_terms"])
    print(f"{len(rows)} labels exported to {TESTSET.name}: {n_ref} with printed English (accuracy test), "
          f"{n_haram} with a Thai haram word (safety test)")


def score(_args):
    if not RESULTS.exists():
        sys.exit(f"{RESULTS.name} not found: download it from Colab into {ROOT}")
    from ocr_test import preprocess_ingredients
    from config import get_settings
    from workflow import adapters
    from workflow.status import aggregate_status

    tests = {r["id"]: r for r in csv.DictReader(open(TESTSET, encoding="utf-8-sig"))}
    results = list(csv.DictReader(open(RESULTS, encoding="utf-8-sig")))
    print("Loading the halal classifier ...")
    classify = adapters.make_classifier(get_settings())

    scored, by_label = [], defaultdict(dict)
    for r in results:
        t = tests[r["id"]]
        text = r["translation"]
        ingredients = [i.strip() for i in preprocess_ingredients(text).split(",") if i.strip()]
        ingredients += [x for x in t["extras"].split("|") if x]
        status = aggregate_status(classify(ingredients)) if ingredients else "No ingredients"
        haram_expected = bool(t["thai_haram_terms"])
        row = {
            "id": r["id"], "model": r["model"], "status": status, "seconds": r["seconds"],
            "chrf": r.get("chrf", ""),
            "codes_dropped": "|".join(missing_codes(t["source"], text)),
            "codes_invented": "|".join(added_codes(t["source"], text)),
            "haram_in_thai": t["thai_haram_terms"],
            "haram_word_kept": (bool(ENGLISH_HARAM.search(text)) if haram_expected else ""),
            "haram_missed": (haram_expected and status == "Halal"),
        }
        scored.append(row)
        by_label[r["id"]][r["model"]] = status

    with open(SCORED, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(scored[0]))
        writer.writeheader()
        writer.writerows(scored)

    print(f"\n========== TRANSLATION COMPARISON ({len(by_label)} labels) ==========\n")
    print(f"{'model':14} {'chrF':>6} {'sec/label':>9} {'codes dropped':>13} {'codes invented':>14} "
          f"{'haram word kept':>15} {'HARAM -> HALAL':>14}")
    for model in sorted({r['model'] for r in scored}):
        rs = [r for r in scored if r["model"] == model]
        chrf = [float(r["chrf"]) for r in rs if r["chrf"]]
        haram = [r for r in rs if r["haram_in_thai"]]
        print(f"{model:14} {sum(chrf) / len(chrf) if chrf else 0:6.1f} "
              f"{sum(float(r['seconds']) for r in rs) / len(rs):9.1f} "
              f"{sum(1 for r in rs if r['codes_dropped']):13} {sum(1 for r in rs if r['codes_invented']):14} "
              f"{sum(1 for r in haram if r['haram_word_kept'])}/{len(haram):<13} "
              f"{sum(1 for r in rs if r['haram_missed']):14}")
    diff = [(i, s) for i, s in by_label.items() if len(set(s.values())) > 1]
    print(f"\nLabels where the translator CHANGED the halal result: {len(diff)}")
    for i, s in diff:
        print(f"  {i}: " + ", ".join(f"{m}={v}" for m, v in s.items()))
    print(f"\nDetails saved to {SCORED.name}. chrF uses the English printed on bilingual labels (approximate).")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["export", "score"])
    args = ap.parse_args()
    export(args) if args.step == "export" else score(args)
