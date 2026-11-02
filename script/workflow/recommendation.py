"""LLM recommendation. This is the ONLY place an LLM is used in the pipeline.

LangChain is used for: prompt template -> chat model -> structured (Pydantic) output -> retry.
If the LLM fails or returns invalid output, a deterministic template built ONLY from real numbers is used,
and the record is labelled source='fallback' so nobody mistakes it for an LLM judgement.
"""
import logging
from typing import Any, Callable, Dict

logger = logging.getLogger(__name__)

DISCLAIMER = ("Decision-support output only. This is not an official halal certification and does not "
              "replace the decision of an authorised halal authority.")

SYSTEM_PROMPT = (
    "You are a business analyst assistant for halal food distribution in Malaysia. "
    "Use ONLY the facts provided. Do not invent prices, competitors, demand figures, statistics or sources. "
    "If something is not provided, do not mention it. "
    "Never state or imply that the product is halal-certified or should be marketed as certified: the halal "
    "result is only an automated screening. If halal status is relevant, say that official certification from "
    "the relevant Malaysian halal authority (for example JAKIM) must be obtained before making halal claims. "
    "Each field must be at most two short sentences."
)
HUMAN_PROMPT = (
    "Product: {product_name}\n"
    "Food category: {category}\n"
    "Halal basis: {halal_basis}\n"
    "Marketability score: {marketability_score:.1f}/100 ({marketability_status})\n"
    "Average category price: RM{average_price:.2f}\n"
    "Category rating score: {average_rating:.1f}/100\n"
    "Google Trend score: {trend_score:.1f}/100\n"
    "Customer sentiment score: {sentiment_score:.1f}/100\n"
    "Demand score: {demand_score:.1f}/100\n"
    "Competition score (higher = less crowded): {competition_score:.1f}/100"
)

_SUITABILITY_BY_STATUS = {"High": "Suitable", "Moderate": "Conditionally suitable", "Low": "Not recommended"}


def _suitability_from_status(status: str) -> str:
    for key, value in _SUITABILITY_BY_STATUS.items():
        if status.startswith(key):
            return value
    return "Conditionally suitable"


def fallback_recommendation(ctx: Dict[str, Any]) -> Dict[str, str]:
    """Deterministic text using only supplied numbers."""
    m = ctx["market"]
    return {
        "risk_assessment": f"Halal basis: {ctx['halal_basis']}. Ongoing compliance checks are still required.",
        "market_opportunity": (f"Category '{ctx['category']}' scored {m['marketability_score']:.1f}/100 "
                               f"({m['marketability_status']})."),
        "business_recommendation": (f"Average category price is RM{m['average_price']:.2f}; "
                                    f"competition score is {m['competition_score']:.1f}/100."),
        "market_strategy": "Review the trend, sentiment and demand scores before choosing channels and pricing.",
        "suitability": _suitability_from_status(m["marketability_status"]),
    }


def format_recommendation(rec: Dict[str, str]) -> str:
    return (
        f"1. Product risk assessment: {rec['risk_assessment']}\n"
        f"2. Market opportunity analysis: {rec['market_opportunity']}\n"
        f"3. Business recommendation: {rec['business_recommendation']}\n"
        f"4. Suggested market strategy: {rec['market_strategy']}\n"
        f"5. Suitability for Malaysian halal market: {rec['suitability']}\n\n"
        f"{DISCLAIMER}"
    )


def _halal_basis(ctx_state: Dict[str, Any]) -> str:
    if ctx_state.get("assessed_status") == "Doubtful":
        return "Doubtful ingredients, approved after staff verification"
    return "All ingredients classified Halal by the screening model"


def build_recommender(settings, chain=None) -> Callable[[Dict[str, Any]], Dict[str, Any]]:
    """Return recommend(state) -> {"text", "source", "model"}. `chain` can be injected for tests."""
    model_name = settings.ollama_model if settings else "unknown"

    if chain is None:
        # Imported lazily so the rest of the project (and tests) work without LangChain installed.
        from langchain_core.prompts import ChatPromptTemplate
        from langchain_ollama import ChatOllama
        from pydantic import BaseModel, Field
        from typing import Literal

        class Recommendation(BaseModel):
            risk_assessment: str = Field(description="Product risk assessment")
            market_opportunity: str = Field(description="Market opportunity analysis")
            business_recommendation: str = Field(description="Business recommendation")
            market_strategy: str = Field(description="Suggested market strategy")
            suitability: Literal["Suitable", "Conditionally suitable", "Not recommended"]

        prompt = ChatPromptTemplate.from_messages([("system", SYSTEM_PROMPT), ("human", HUMAN_PROMPT)])
        llm = ChatOllama(model=settings.ollama_model, base_url=settings.ollama_base_url, temperature=0.2)
        # json_schema mode uses Ollama's structured-output support, so it does not need native tool calling.
        chain = (prompt | llm.with_structured_output(Recommendation, method="json_schema")
                 ).with_retry(stop_after_attempt=2)

    def recommend(state: Dict[str, Any]) -> Dict[str, Any]:
        m = state["market"]
        variables = {
            "product_name": state["product_name"], "category": state["category"],
            "halal_basis": _halal_basis(state), **{k: m[k] for k in (
                "marketability_score", "marketability_status", "average_price", "average_rating",
                "trend_score", "sentiment_score", "demand_score", "competition_score")},
        }
        try:
            out = chain.invoke(variables)
            rec = out.model_dump() if hasattr(out, "model_dump") else dict(out)
            required = ("risk_assessment", "market_opportunity", "business_recommendation",
                        "market_strategy", "suitability")
            if not all(isinstance(rec.get(k), str) and rec[k].strip() for k in required):
                raise ValueError("LLM output missing required fields")
            return {"text": format_recommendation(rec), "source": "llm", "model": model_name}
        except Exception as exc:  # LLM down, invalid JSON, timeout...
            logger.warning("LLM recommendation failed (%s); using deterministic fallback", exc)
            rec = fallback_recommendation({"halal_basis": _halal_basis(state), "category": state["category"],
                                           "market": m})
            return {"text": format_recommendation(rec), "source": "fallback", "model": None}

    return recommend
