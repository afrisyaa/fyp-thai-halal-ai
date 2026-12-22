"""Risk words: signs that an ingredient MIGHT come from a haram source, even when no haram keyword matches.

Two strengths, both aimed at the worst error, haram -> halal (a false negative):
  HARD  meat / animal origin. Halal slaughter can't be proven from a Thai label, so an SVM "Halal" is
        overruled to Doubtful (the animal-origin guard), and the LLM may never clear it.
  SOFT  ingredients whose source varies (flavourings, alcohol carriers, enzymes, cheese...). The SVM's answer
        stands, the LLM reviewer may raise it to Doubtful, but the LLM may never clear it to Halal.
Fish and seafood are deliberately absent: they need no slaughter.
"""
import re
from typing import Optional

from .reference import _norm

HARD_RISK = ("meat", "chicken", "beef", "duck", "mutton", "lamb", "goat", "turkey", "veal", "bone",
             "collagen", "tallow", "sausage", "animal", "meatball")
SOFT_RISK = ("flavor", "flavour", "flavoring", "flavouring", "alcohol", "ethanol", "enzyme", "cheese",
             "whey", "extract", "broth", "stock", "shortening", "glycerin", "glycerol", "stearate")


# "fish meat", "crab meat", "coconut meat" are not slaughter concerns: remove them before looking for "meat"
_NOT_SLAUGHTER = re.compile(r"(?<![a-z])(fish|crab|shrimp|prawn|lobster|squid|octopus|clam|mussel|oyster|"
                            r"scallop|seafood|coconut)\s+meats?(?![a-z])")


def _compile(words):
    return [(w, re.compile(r"(?<![a-z])" + re.escape(w) + r"(?:s|es)?(?![a-z])")) for w in words]


_HARD = _compile(HARD_RISK)
_SOFT = _compile(SOFT_RISK)


def _text(ingredient: str) -> str:
    return _NOT_SLAUGHTER.sub(" ", _norm(ingredient))


def hard_risk(ingredient: str) -> Optional[str]:
    """The first meat / animal-origin word in the ingredient, or None."""
    text = _text(ingredient)
    return next((w for w, p in _HARD if p.search(text)), None)


def any_risk(ingredient: str) -> Optional[str]:
    """The first hard or soft risk word, or None. An ingredient with any risk word is never cleared by the LLM."""
    text = _text(ingredient)
    return next((w for w, p in _HARD + _SOFT if p.search(text)), None)
