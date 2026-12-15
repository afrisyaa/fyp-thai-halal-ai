"""Graph nodes. Each node is a small function: state in -> partial state update out.

Kinds of node here (and why they are NOT all "agents"):
  deterministic : validate/OCR-call/text processing/save_*/reject_*/fail  -> plain functions
  ML inference  : assess_halal (SVM + E-code reference), categorize (SVM)   -> plain functions
  data analysis : market                                                   -> plain function
  LLM           : reason_ingredients, recommend                            -> LangChain chains
  human         : await_staff (LangGraph interrupt)
Dependencies (OCR, SVMs, DB, LLM) are injected, so tests can replace them with fakes.
"""
import logging
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Tuple

from .routing import is_eligible_for_analysis
from .status import DOUBTFUL, aggregate_status, normalize_status

logger = logging.getLogger(__name__)


@dataclass
class Services:
    ocr: Callable[[str], str]                                   # image_path -> raw text
    process_text: Callable[..., Tuple[str, List[str]]]          # (raw, product_name) -> (english, ingredients)
    classify: Callable[[List[str]], List[Dict[str, Any]]]       # ingredients -> per-ingredient results
    categorize: Callable[[str, str], str]                       # (product_name, ingredients_text) -> category
    analyze_market: Callable[[str, str], Dict[str, Any]]        # (ingredients_text, category) -> metrics
    # (product_name, ingredient results) -> reviewed results; None = rules only (no LLM review)
    reason: Optional[Callable[[str, List[Dict[str, Any]]], List[Dict[str, Any]]]] = None


class NotEligibleError(RuntimeError):
    pass


def _require_eligible(state) -> None:
    """Defence in depth: even if the graph were mis-wired, downstream stages refuse ineligible products."""
    if not is_eligible_for_analysis(state):
        raise NotEligibleError("Product is not eligible for category/market/recommendation stages")


def guarded(stage: str, fn):
    """Convert any exception into state['error'] so the graph routes to the 'fail' node instead of crashing."""
    def wrapper(state):
        try:
            return fn(state)
        except Exception as exc:
            logger.exception("Stage %s failed", stage)
            return {"error": f"{type(exc).__name__}: {exc}", "failed_stage": stage}
    wrapper.__name__ = stage
    return wrapper


def build_nodes(svc: Services, repo, recommender) -> Dict[str, Callable]:
    def ocr(state):
        raw = svc.ocr(state["image_path"])
        if not raw or not raw.strip():
            raise ValueError("OCR returned no text")
        return {"raw_ocr_text": raw}

    def process_text(state):
        # the product name goes along so haram words in it ("Pork Burger") are caught even if OCR fails
        translated, ingredients = svc.process_text(state["raw_ocr_text"], state.get("product_name", ""))
        if not ingredients:
            raise ValueError("No ingredients could be extracted from the label text")
        return {"translated_text": translated, "ingredients": ingredients}

    def assess_halal(state):
        results = svc.classify(state["ingredients"])
        for r in results:
            r["status"] = normalize_status(r.get("status"))
        return {"ingredient_results": results, "assessed_status": aggregate_status(results)}

    def reason_ingredients(state):
        # LLM review of the ingredients the rules could not settle. The reasoner itself enforces what the LLM
        # may change and returns the input unchanged if the LLM fails, so a review can never break a product.
        if svc.reason is None:
            return {}
        try:
            results = svc.reason(state.get("product_name", ""), state["ingredient_results"])
        except Exception:
            logger.exception("Ingredient review unavailable; keeping rule-based results")
            return {}
        for r in results:
            r["status"] = normalize_status(r.get("status"))
        return {"ingredient_results": results, "assessed_status": aggregate_status(results)}

    def save_assessment(state):
        repo.save_assessment(state["product_id"], state["raw_ocr_text"], state["translated_text"],
                             ", ".join(state["ingredients"]), state["ingredient_results"],
                             state["assessed_status"])
        return {}

    def reject_non_halal(state):
        repo.set_workflow_status(state["product_id"], "Rejected Non-Halal")
        return {"outcome": "Non-Halal ingredients were detected. Market analysis was not performed. "
                           "Please revise the ingredients."}

    # Doubtful path -------------------------------------------------------------------------
    def open_verification(state):
        repo.open_verification(state["product_id"])          # idempotent
        return {}

    def await_staff(state):
        # NOTE: LangGraph re-runs this whole node on resume, so it must contain NO side effects before interrupt().
        from langgraph.types import interrupt
        doubtful = [r["ingredient"] for r in state["ingredient_results"] if r["status"] == DOUBTFUL]
        answer = interrupt({"product_id": state["product_id"], "product_name": state["product_name"],
                            "doubtful_ingredients": doubtful, "raw_ocr_text": state["raw_ocr_text"],
                            "translated_text": state["translated_text"]})
        return {"verification": {"decision": answer["decision"], "staff_id": answer["staff_id"],
                                 "remarks": answer.get("remarks", "")}}

    def record_decision(state):
        v = state["verification"]
        stored = repo.record_verification(state["product_id"], v["staff_id"], v["decision"], v.get("remarks", ""))
        return {"verification": {**v, "decision": stored}}   # DB value wins

    def reject_after_review(state):
        return {"outcome": "Staff rejected this product after manual review. Market analysis was not performed."}

    # Eligible path -------------------------------------------------------------------------
    def categorize(state):
        _require_eligible(state)
        return {"category": svc.categorize(state["product_name"], ", ".join(state["ingredients"]))}

    def market(state):
        _require_eligible(state)
        return {"market": svc.analyze_market(", ".join(state["ingredients"]), state["category"])}

    def recommend(state):
        _require_eligible(state)
        return {"recommendation": recommender(state)}

    def save_results(state):
        _require_eligible(state)
        rec = state["recommendation"]
        repo.save_analysis(state["product_id"], state["category"], state["market"],
                           rec["text"], rec["source"], rec.get("model"))
        return {"outcome": "Analysis completed."}

    def fail(state):
        stage = state.get("failed_stage", "unknown")
        message = state.get("error", "Unexpected workflow state")
        try:
            repo.mark_failed(state["product_id"], stage, message)
        except Exception:
            logger.exception("Could not record failure in database")
        return {"outcome": f"Processing failed at stage '{stage}'. It can be retried."}

    fns = {"ocr": ocr, "process_text": process_text, "assess_halal": assess_halal,
           "reason_ingredients": reason_ingredients, "save_assessment": save_assessment, "reject_non_halal": reject_non_halal,
           "open_verification": open_verification, "await_staff": await_staff,
           "record_decision": record_decision, "reject_after_review": reject_after_review,
           "categorize": categorize, "market": market, "recommend": recommend, "save_results": save_results}
    # await_staff is NOT guarded: LangGraph implements interrupt() by raising an exception,
    # and a blanket try/except would swallow the pause.
    nodes = {name: (f if name == "await_staff" else guarded(name, f)) for name, f in fns.items()}
    nodes["fail"] = fail
    return nodes
