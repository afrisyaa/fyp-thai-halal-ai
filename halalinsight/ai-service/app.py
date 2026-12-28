import logging
import os
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from config import get_settings
from workflow import adapters
from workflow.product_th import english_name, translate_names, translate_product
from workflow.reasoning import build_reasoner
from workflow.recommendation import build_recommender
from workflow.recommendation_th import translate_recommendation
from workflow.status import aggregate_status


app = FastAPI(title="Thai Halal AI Service")
logger = logging.getLogger(__name__)


class AnalyzeRequest(BaseModel):
    product_name: str
    image_path: str
    category: Optional[str] = None
    staff_approved: bool = False


class MarketAnalysisRequest(BaseModel):
    product_name: str
    ingredient_text: str
    ai_status: str
    staff_approved: bool
    remarks: str = ""


class TranslateRecommendationRequest(BaseModel):
    text: str


class TranslateProductRequest(BaseModel):
    ingredients: List[str] = []
    note: str = ""


class TranslateNamesRequest(BaseModel):
    names: List[str]


def review_ingredients(product_name: str, results: list, settings) -> list:
    """LLM review of the ingredients the rules and the SVM could not settle (workflow/reasoning.py).
    If the LLM is not available, the rule-based results are kept."""
    if not settings.reasoning_enabled:
        return results
    try:
        return build_reasoner(settings)(product_name, results)
    except Exception:
        logger.exception("Ingredient review unavailable; keeping rule-based results")
        return results


def run_market_analysis(
    product_name: str,
    ingredient_text: str,
    assessed_status: str,
    staff_approved: bool = False,
    remarks: str = "",
):
    # the category SVM was trained on English, so a Thai name is translated first
    product_name = english_name(product_name, get_settings())
    category = adapters.make_categorizer()(product_name, ingredient_text)
    market = adapters.make_market_analyzer()(ingredient_text, category)
    state = {
        "product_name": product_name,
        "category": category,
        "assessed_status": assessed_status,
        "market": market,
    }
    if staff_approved:
        state["verification"] = {"remarks": remarks}

    recommendation = build_recommender(get_settings())(state)
    return {
        "category": category,
        "market_analysis": market,
        "recommendation": recommendation,
    }


@app.post("/analyze")
def analyze(request: AnalyzeRequest):
    settings = get_settings()
    image_path = Path(request.image_path)
    if not image_path.is_file():
        raise HTTPException(status_code=404, detail="Image not found")
    if image_path.suffix.lower() not in settings.allowed_image_extensions:
        raise HTTPException(status_code=422, detail="Unsupported image type")
    if image_path.stat().st_size > settings.max_image_bytes:
        raise HTTPException(status_code=422, detail="Image is too large")

    try:
        ocr = adapters.make_ocr(settings)
        process_text = adapters.make_text_processor(settings)
        classify = adapters.make_classifier(settings)

        raw_text = ocr(str(image_path))
        translated_text, ingredients = process_text(raw_text, request.product_name)
        ingredient_results = review_ingredients(request.product_name, classify(ingredients), settings)
        assessed_status = aggregate_status(ingredient_results)

        category = request.category
        market = None
        recommendation = None

        eligible = assessed_status == "Halal" or (
            assessed_status == "Doubtful" and request.staff_approved
        )
        if eligible:
            results = run_market_analysis(
                request.product_name,
                ", ".join(ingredients),
                assessed_status,
                request.staff_approved,
                "Approved by staff" if request.staff_approved else "",
            )
            category = results["category"]
            market = results["market_analysis"]
            recommendation = results["recommendation"]

        return {
            "raw_ocr_text": raw_text,
            "translated_text": translated_text,
            "ingredient_text": ", ".join(ingredients),
            "ingredient_results": ingredient_results,
            "ai_status": assessed_status,
            "category": category,
            "market_analysis": market,
            "recommendation": recommendation,
        }
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"{type(exc).__name__}: {exc}") from exc


@app.post("/market-analysis")
def market_analysis(request: MarketAnalysisRequest):
    if not request.staff_approved or request.ai_status != "Doubtful":
        raise HTTPException(
            status_code=422,
            detail="Market analysis after verification requires an AI-doubtful product approved by staff.",
        )
    if not request.ingredient_text.strip():
        raise HTTPException(status_code=422, detail="No analyzed ingredient text is available.")

    try:
        return run_market_analysis(
            request.product_name,
            request.ingredient_text,
            request.ai_status,
            staff_approved=True,
            remarks=request.remarks,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"{type(exc).__name__}: {exc}") from exc


@app.post("/translate-recommendation")
def translate_recommendation_th(request: TranslateRecommendationRequest):
    """Thai version of a finished recommendation, for the Thai distributor pages."""
    try:
        return {"text": translate_recommendation(request.text, get_settings())}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.post("/translate-product")
def translate_product_th(request: TranslateProductRequest):
    """Thai names for the ingredients and the officer's note. Display only, the halal result is not touched."""
    return translate_product(request.ingredients, request.note, get_settings())


@app.post("/translate-names")
def translate_product_names(request: TranslateNamesRequest):
    """English product names for the halal officer, when the distributor typed the name in Thai."""
    return {"names": translate_names(request.names, get_settings())}


@app.get("/health")
def health():
    return {"status": "ok"}
