"""Helpers for batch-checking labelled images. Pure logic: the real OCR / translator / SVM are injected."""
from collections import Counter
from typing import Callable, Dict, List, Optional

from .status import DOUBTFUL, HALAL, NON_HALAL, aggregate_status

_FOLDER_MAP = {"halal": HALAL, "non-halal": NON_HALAL, "nonhalal": NON_HALAL,
               "haram": NON_HALAL, "doubtful": DOUBTFUL}


def expected_from_folder(name: str) -> Optional[str]:
    """Map a dataset folder name (HALAL / DOUBTFUL / NON-HALAL...) to a status; None if unrecognised."""
    return _FOLDER_MAP.get(name.strip().lower().replace("_", "-").replace(" ", "-"))


def _describe(r: Dict) -> str:
    """'salt [Doubtful/svm_low_confidence 41.5]' -- confidence only when the classifier gave one."""
    conf = r.get("confidence")
    return f"{r['ingredient']} [{r['status']}/{r.get('source', '')}{'' if conf is None else f' {conf}'}]"


def evaluate_image(path, expected: str, ocr: Callable, process: Callable, classify: Callable) -> Dict:
    row = {"file": str(path), "expected": expected, "predicted": "", "match": "", "n_ingredients": 0,
           "doubtful": "", "non_halal": "", "detail": "", "error": "", "raw_ocr": "", "translated": "",
           "llm_notes": ""}
    try:
        raw = ocr(str(path))
        if not raw or not raw.strip():
            raise ValueError("OCR returned no text")
        row["raw_ocr"] = raw                       # kept even if a later stage fails, for offline debugging
        translated, ingredients = process(raw)
        row["translated"] = translated
        if not ingredients:
            raise ValueError("no ingredients extracted")
        results: List[Dict] = classify(ingredients)
        predicted = aggregate_status(results)
        row.update(
            predicted=predicted, match=str(predicted == expected), n_ingredients=len(results),
            doubtful="; ".join(r["ingredient"] for r in results if r["status"] == DOUBTFUL),
            non_halal="; ".join(r["ingredient"] for r in results if r["status"] == NON_HALAL),
            detail="; ".join(_describe(r) for r in results),
            # the LLM reviewer's explanation per ingredient (only when --reasoning is on)
            llm_notes=" | ".join(f"{r['ingredient']} [{r['status']}]: {r['llm_reason']}"
                                 for r in results if r.get("llm_reason")))
    except Exception as exc:  # one bad image must not stop the batch
        row["error"] = f"{type(exc).__name__}: {exc}"
    return row


def summarize(rows: List[Dict]) -> Dict:
    ok = [r for r in rows if not r["error"]]
    n_ing = sum(r["n_ingredients"] for r in ok)
    n_doubt = sum(len([x for x in r["doubtful"].split("; ") if x]) for r in ok)
    return {"images": len(rows), "errors": len(rows) - len(ok),
            "correct": sum(1 for r in ok if r["match"] == "True"),
            "confusion": Counter((r["expected"], r["predicted"]) for r in ok),
            "doubtful_ingredient_rate": (n_doubt / n_ing) if n_ing else 0.0}
