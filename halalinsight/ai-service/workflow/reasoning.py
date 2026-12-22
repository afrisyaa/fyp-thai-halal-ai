"""LLM ingredient reasoning (supervisor's request): an LLM, through LangChain, reviews the ingredients that the
rule-based checks could not settle, and explains each decision for the halal officer.

For every ingredient the LLM gives: a status, a risk category, what the ingredient is and where it usually comes
from, and what the halal officer should check. The explanation is stored for staff (ingredient_results.llm_reason).

What the LLM may do is decided HERE, in code, not by the LLM (see apply_review):
  * clear to Halal  only an ingredient the SVM was unsure about (svm_low_confidence / no_known_terms), with risk
                    "none" (or "not_an_ingredient": nutrition text, instructions) and no risk word
                    (risk.any_risk). Fewer false alarms.
  * raise to Doubtful  an ingredient the SVM called Halal, only when the LLM names a CONCRETE haram risk (pork,
                    alcohol, animal slaughter, insect, blood). "Could be from anything" is not enough: the first
                    test raised anchovy, vitamins and "preservative". Fewer haram -> halal misses.
                    An LLM "Non-Halal" is capped at Doubtful: it never rejects alone.
  * never touch     E-code table results, keyword hits (pork, lard, gelatin...), the known-halal list,
                    items found outside the ingredient list, meat/animal words, SVM-haram items.
If the LLM is down or answers badly, every ingredient keeps its rule-based result. A failed review must never
make a product look more halal.
"""
import logging
import os
from typing import Any, Callable, Dict, List, Literal

from .risk import any_risk
from .status import DOUBTFUL, HALAL, NON_HALAL

logger = logging.getLogger(__name__)

CLEARABLE = ("svm_low_confidence", "no_known_terms")   # unsure: the LLM may clear (no risk word) or keep Doubtful
RAISABLE = ("svm",)                                      # SVM said Halal: the LLM may only raise
RISKS = ("none", "pork", "alcohol", "animal_slaughter", "insect", "blood", "unclear_source", "not_an_ingredient")
CONCRETE_RISKS = ("pork", "alcohol", "animal_slaughter", "insect", "blood")   # the only grounds for raising

SYSTEM_PROMPT = (
    "You are a halal food-ingredient reviewer helping a halal officer in Malaysia. "
    "For each ingredient explain what it is and where it usually comes from, then judge whether it can come "
    "from a haram source.\n"
    "Risk categories:\n"
    "- pork: pig or pig derivatives (lard, pork gelatin, bacon, ham).\n"
    "- alcohol: alcoholic drinks or ingredients usually made with them (wine, rum, mirin, sake, alcohol carriers).\n"
    "- animal_slaughter: meat, animal fat or animal-derived additives whose animal or slaughter method is unknown "
    "(beef fat, gelatin, animal rennet, L-cysteine from feathers).\n"
    "- insect: insect-derived ingredients such as carmine/cochineal.\n"
    "- blood: blood or blood products.\n"
    "- unclear_source: could be plant or animal, but the name gives no sign either way.\n"
    "- none: plant, mineral, synthetic, microbial, dairy, egg, fish or seafood.\n"
    "- not_an_ingredient: nutrition-panel text, instructions, storage text or other label text.\n"
    "Rules:\n"
    "1. Fish and seafood (anchovy, shrimp, crab, squid) are halal: risk 'none'.\n"
    "2. Generic class names (preservative, antioxidant, colour, thickener, stabiliser, vitamin, acidity "
    "regulator) are not haram by themselves: use 'unclear_source' only if such additives are commonly animal-"
    "derived, otherwise 'none'.\n"
    "3. Status 'Halal' only with risk 'none' or 'not_an_ingredient'. Status 'Non-Halal' only when the name itself "
    "states a haram source. Otherwise 'Doubtful'.\n"
    "4. Judge only from the ingredient name and general food knowledge. Never invent brands, suppliers, "
    "certifications, percentages or test results.\n"
    "5. 'about': one sentence on what it is and its usual source. 'check': what the halal officer should verify, "
    "or an empty string if nothing.\n"
    "{format_instructions}"
)
HUMAN_PROMPT = "Product: {product_name}\nIngredients to review:\n{ingredients}"


def _pydantic_models():
    from pydantic import BaseModel, Field

    class IngredientReview(BaseModel):
        ingredient: str = Field(description="the ingredient exactly as given")
        status: Literal["Halal", "Doubtful", "Non-Halal"]
        risk: Literal[RISKS]
        about: str = Field(description="what it is and its usual source, one sentence")
        check: str = Field(default="", description="what the halal officer should verify, or empty")

    class Review(BaseModel):
        items: List[IngredientReview]

    return Review


def candidates(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Ingredients the LLM is allowed to look at."""
    return [r for r in results if r.get("source") in CLEARABLE + RAISABLE]


def apply_review(results: List[Dict[str, Any]], reviews: List[Dict[str, str]]) -> List[Dict[str, Any]]:
    """Merge the LLM's answers into the rule-based results, enforcing what the LLM is allowed to change."""
    by_name = {str(r.get("ingredient", "")).strip().lower(): r for r in reviews}
    out = []
    for r in results:
        review = by_name.get(str(r["ingredient"]).strip().lower())
        source = r.get("source")
        if not review or source not in CLEARABLE + RAISABLE:
            out.append(r)
            continue
        llm_status, risk = review.get("status"), review.get("risk", "unclear_source")
        new = {**r, "llm_reason": explanation(review)}
        if (source in CLEARABLE and risk in ("none", "not_an_ingredient")
                and (llm_status == HALAL or risk == "not_an_ingredient") and not any_risk(r["ingredient"])):
            new.update(status=HALAL, source="llm_cleared")
        elif source in RAISABLE and llm_status in (DOUBTFUL, NON_HALAL) and risk in CONCRETE_RISKS:
            new.update(status=DOUBTFUL, source=f"llm_raised:{risk}")   # capped: the LLM never rejects alone
        out.append(new)
    return out


def explanation(review: Dict[str, str]) -> str:
    """The text the halal officer reads: what the ingredient is, the risk, and what to verify."""
    about = str(review.get("about", "")).strip()
    check = str(review.get("check", "")).strip()
    risk = review.get("risk", "")
    parts = [about] + ([f"Risk: {risk.replace('_', ' ')}."] if risk and risk != "none" else []) \
        + ([f"Check: {check}"] if check else [])
    return " ".join(p for p in parts if p)[:600]


def build_reasoner(settings, chain=None, attempts: int = 2) -> Callable[[str, List[Dict[str, Any]]], List[Dict]]:
    """reason(product_name, ingredient_results) -> reviewed results. `chain` can be injected for tests."""
    if chain is None:
        from langchain_core.output_parsers import PydanticOutputParser
        from langchain_core.prompts import ChatPromptTemplate
        from langchain_openai import ChatOpenAI

        api_key = os.getenv("TYPHOON_OCR_API_KEY", "")
        if not api_key:
            raise RuntimeError("TYPHOON_OCR_API_KEY is not set")
        parser = PydanticOutputParser(pydantic_object=_pydantic_models())
        prompt = ChatPromptTemplate.from_messages([("system", SYSTEM_PROMPT), ("human", HUMAN_PROMPT)]
                                                  ).partial(format_instructions=parser.get_format_instructions())
        # Typhoon speaks the OpenAI chat API, so LangChain's OpenAI client works with its base URL
        llm = ChatOpenAI(model=settings.reasoning_model, base_url=settings.typhoon_base_url, api_key=api_key,
                         temperature=0, timeout=settings.translation_timeout, max_retries=2)
        chain = prompt | llm | parser

    def reason(product_name: str, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        todo = candidates(results)
        if not todo:
            return results
        listing = "\n".join(f"- {r['ingredient']}" for r in todo)
        for attempt in range(1, attempts + 1):
            try:
                out = chain.invoke({"product_name": product_name or "(unknown)", "ingredients": listing})
                items = out.model_dump()["items"] if hasattr(out, "model_dump") else out["items"]
                return apply_review(results, items)
            except Exception as exc:                            # LLM down, bad JSON, timeout...
                logger.warning("LLM ingredient review failed (attempt %d/%d): %s", attempt, attempts, exc)
        logger.warning("LLM ingredient review skipped: rule-based results kept")
        return results

    return reason
