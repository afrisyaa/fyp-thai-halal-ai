"""LLM recommendation. This is the ONLY place an LLM is used in the pipeline.

LangChain is used for: prompt template -> chat model -> structured (Pydantic) output -> retry.
The LLM only WRITES the text. Decisions stay in code:
  * suitability comes from the marketability score band, never from the LLM;
  * every number the LLM writes must be one of the numbers it was given, otherwise the answer is rejected.
Models are tried in order: gpt-oss-120b on Groq (cloud, needs GROQ_API_KEY), then the local Ollama model (phi3)
as an offline backup. If every model fails, a deterministic template built ONLY from real numbers is used, and the
record is labelled source='fallback' so nobody mistakes it for an LLM judgement.
"""
import logging
import os
import re
from typing import Any, Callable, Dict, Iterable, List, Optional, Tuple

logger = logging.getLogger(__name__)

DISCLAIMER = ("Decision-support output only. This is not an official halal certification and does not "
              "replace the decision of an authorised halal authority.")

SYSTEM_PROMPT = (
    "You write short business recommendations for a distributor who wants to sell a Thai packaged-food "
    "product in Malaysia.\n"
    "Rules:\n"
    "1. Use ONLY the facts in the user message. Every number you write must be copied exactly from those "
    "facts. Do not invent prices, percentages, risk levels, competitors, brands, demand figures, statistics "
    "or sources. If a fact is not given, do not mention it or guess it.\n"
    "2. The overall suitability rating is decided by the system. Your text must agree with it; do not "
    "contradict or re-rate it.\n"
    "3. The halal result is an automated screening, sometimes confirmed by staff. Never state or imply that "
    "the product is halal-certified. If staff approved the ingredients, do not suggest changing the "
    "ingredients. You may say that official certification from the Malaysian halal authority (JAKIM) is "
    "needed before putting a halal claim on the packaging.\n"
    "4. Base advice on the scores: a low score is a weakness to address, a high score is a strength to use.\n"
    "5. Plain English. Each field at most two short sentences."
)

HUMAN_PROMPT = (
    "Product: {product_name}\n"
    "Food category: {category}\n"
    "Halal screening: {halal_basis}\n"
    "\n"
    "Market facts for this category in Malaysia (scores are 0-100, higher is better):\n"
    "- Marketability score: {marketability_score:.1f} ({marketability_status})\n"
    "- Google Trends interest: {trend_score:.1f}\n"
    "- Customer review sentiment: {sentiment_score:.1f}\n"
    "- Demand (reviews and ratings): {demand_score:.1f}\n"
    "- Customer rating: {average_rating:.1f}\n"
    "- Competition score (higher = fewer competing brands): {competition_score:.1f}, meaning {competition_meaning}\n"
    "- Average price in this category: RM{average_price:.2f}\n"
    "{price_line}"
    "{preference_line}"
    "\n"
    "Overall suitability decided by the system: {suitability}\n"
    "\n"
    "Write: halal_status (what the screening result means for selling), market_opportunity (strengths and "
    "weaknesses from the scores), business_recommendation (one concrete next step), market_strategy (pricing "
    "and positioning using the price range and customer words if given)."
)

_SUITABILITY_BY_STATUS = {"High": "Suitable", "Moderate": "Conditionally suitable", "Low": "Not recommended"}
FIELDS = ("halal_status", "market_opportunity", "business_recommendation", "market_strategy")
_NUMBER_RE = re.compile(r"\d+(?:\.\d+)?")


def suitability_from_status(status: str) -> str:
    for key, value in _SUITABILITY_BY_STATUS.items():
        if status.startswith(key):
            return value
    return "Conditionally suitable"


def halal_basis(state: Dict[str, Any]) -> str:
    if state.get("assessed_status") == "Doubtful":
        v = state.get("verification") or {}
        remarks = (v.get("remarks") or "").strip()
        return ("Some ingredients were Doubtful in the automated screening; a staff member reviewed them and "
                "APPROVED the product." + (f" Staff remarks: {remarks}" if remarks else ""))
    return "All ingredients were classified Halal by the automated screening."


def competition_meaning(score: float) -> str:
    """Spelled out by code: in the comparison, some LLMs read a LOW competition score as 'few rivals'."""
    if score <= 30:
        return "a crowded market with many competing brands (a weakness)"
    if score <= 50:
        return "a fairly crowded market (a weakness)"
    if score <= 70:
        return "a moderately crowded market"
    return "few competing brands (a strength)"


def prompt_variables(state: Dict[str, Any]) -> Dict[str, Any]:
    m = state["market"]
    price_line = (f"- Suggested selling price range: RM{m['suggested_price_min']:.2f} - "
                  f"RM{m['suggested_price_max']:.2f}\n" if "suggested_price_min" in m else "")
    prefs = m.get("top_preferences") or []
    preference_line = (f"- Words customers use most in positive reviews: {', '.join(prefs)}\n" if prefs else "")
    return {
        "product_name": state["product_name"], "category": state["category"], "halal_basis": halal_basis(state),
        "price_line": price_line, "preference_line": preference_line,
        "competition_meaning": competition_meaning(m["competition_score"]),
        "suitability": suitability_from_status(m["marketability_status"]),
        **{k: m[k] for k in ("marketability_score", "marketability_status", "average_price", "average_rating",
                             "trend_score", "sentiment_score", "demand_score", "competition_score")},
    }


def invented_numbers(texts: Iterable[str], facts: Iterable[str]) -> List[str]:
    """Numbers in the LLM text that do not appear (within rounding) in the facts it was given."""
    allowed = [float(n) for fact in facts for n in _NUMBER_RE.findall(fact)]
    bad = []
    for text in texts:
        for n in _NUMBER_RE.findall(text):
            if not any(abs(float(n) - a) <= 0.051 for a in allowed):
                bad.append(n)
    return bad


def fallback_recommendation(variables: Dict[str, Any]) -> Dict[str, str]:
    """Deterministic text using only supplied numbers."""
    v = variables
    return {
        "halal_status": v["halal_basis"] + " Obtain JAKIM certification before making any halal claim.",
        "market_opportunity": (f"Category '{v['category']}' scored {v['marketability_score']:.1f}/100 "
                               f"({v['marketability_status']})."),
        "business_recommendation": (f"Average category price is RM{v['average_price']:.2f}; "
                                    f"competition score is {v['competition_score']:.1f}/100."),
        "market_strategy": "Review the trend, sentiment and demand scores before choosing channels and pricing.",
        "suitability": v["suitability"],
    }


def format_recommendation(rec: Dict[str, str]) -> str:
    return (
        f"1. Halal screening status: {rec['halal_status']}\n"
        f"2. Market opportunity analysis: {rec['market_opportunity']}\n"
        f"3. Business recommendation: {rec['business_recommendation']}\n"
        f"4. Suggested market strategy: {rec['market_strategy']}\n"
        f"5. Suitability for Malaysian halal market: {rec['suitability']}\n\n"
        f"{DISCLAIMER}"
    )


def _recommendation_model():
    from pydantic import BaseModel, Field

    class Recommendation(BaseModel):
        halal_status: str = Field(description="What the halal screening result means for selling")
        market_opportunity: str = Field(description="Strengths and weaknesses from the given scores")
        business_recommendation: str = Field(description="One concrete next step")
        market_strategy: str = Field(description="Pricing and positioning from the given facts")

    return Recommendation


def groq_chain(settings, api_key: str):
    """gpt-oss-120b on Groq (cloud, free tier). Groq speaks the OpenAI chat API, so LangChain's OpenAI client works.
    Chosen after comparing phi3, Typhoon, Gemini and gpt-oss (experiments/compare_llm.py): fastest (~1 s) and it read
    the competition score correctly."""
    from langchain_core.output_parsers import PydanticOutputParser
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_openai import ChatOpenAI

    parser = PydanticOutputParser(pydantic_object=_recommendation_model())
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT + "\n\n{format_instructions}"), ("human", HUMAN_PROMPT),
    ]).partial(format_instructions=parser.get_format_instructions())
    # short timeout and no client retries, so a Groq outage moves on to the backup quickly
    llm = ChatOpenAI(model=settings.groq_model, base_url=settings.groq_base_url, api_key=api_key,
                     temperature=0.2, timeout=settings.groq_timeout, max_retries=0)
    return prompt | llm | parser


def ollama_chain(settings):
    """Local model through Ollama (phi3). Offline backup when Groq is not available."""
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_ollama import ChatOllama

    prompt = ChatPromptTemplate.from_messages([("system", SYSTEM_PROMPT), ("human", HUMAN_PROMPT)])
    llm = ChatOllama(model=settings.ollama_model, base_url=settings.ollama_base_url, temperature=0.2)
    # json_schema mode uses Ollama's structured-output support, so it does not need native tool calling.
    return (prompt | llm.with_structured_output(_recommendation_model(), method="json_schema")
            ).with_retry(stop_after_attempt=2)


def default_chains(settings) -> List[Tuple[str, Any]]:
    """Order of models to try: Groq (if a key is set), then Ollama. Imported lazily so the rest of the project
    (and tests) work without LangChain installed."""
    chains = []
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    if groq_key:
        chains.append((f"groq:{settings.groq_model}", groq_chain(settings, groq_key)))
    chains.append((settings.ollama_model, ollama_chain(settings)))
    return chains


def build_recommender(settings, chain=None, attempts: int = 2,
                      chains: Optional[List[Tuple[str, Any]]] = None) -> Callable[[Dict[str, Any]], Dict[str, Any]]:
    """Return recommend(state) -> {"text", "source", "model"}.

    Tries each model in `chains` in order (default: Groq, then Ollama). If all of them fail, the deterministic
    template is used. `chain` (a single model) or `chains` can be injected for tests."""
    if chains is None:
        if chain is not None:
            chains = [(getattr(settings, "ollama_model", "unknown"), chain)]
        else:
            chains = default_chains(settings)

    def recommend(state: Dict[str, Any]) -> Dict[str, Any]:
        variables = prompt_variables(state)
        facts = [HUMAN_PROMPT.format(**variables)]
        for model_name, model_chain in chains:
            for _ in range(attempts):
                try:
                    out = model_chain.invoke(variables)
                except Exception as exc:  # model down, timeout, invalid JSON...
                    logger.warning("LLM recommendation rejected (%s: %s: %s)", model_name, type(exc).__name__, exc)
                    if not isinstance(exc, ValueError):
                        break             # the model itself is unavailable: go straight to the next one
                    continue
                rec = out.model_dump() if hasattr(out, "model_dump") else dict(out)
                if not all(isinstance(rec.get(k), str) and rec[k].strip() for k in FIELDS):
                    logger.warning("LLM recommendation rejected (%s: output missing required fields)", model_name)
                    continue
                bad = invented_numbers([rec[k] for k in FIELDS], facts)
                if bad:
                    logger.warning("LLM recommendation rejected (%s: used numbers that were not in the data: %s)",
                                   model_name, ", ".join(bad))
                    continue
                rec = {k: rec[k].strip() for k in FIELDS}
                rec["suitability"] = variables["suitability"]          # decided by code, not the LLM
                return {"text": format_recommendation(rec), "source": "llm", "model": model_name}
        logger.warning("Using deterministic fallback recommendation")
        return {"text": format_recommendation(fallback_recommendation(variables)), "source": "fallback",
                "model": None}

    return recommend
