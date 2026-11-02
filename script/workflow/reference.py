"""Keyword reference for ingredients whose halal status depends on origin (gelatin, rennet...) or that are
clearly haram (pork, wine...). Checked BEFORE the SVM, so the SVM never overrules it.

CSV columns: term,status,note      status must be 'haram' or 'doubtful'.
If several terms match one ingredient, the most severe wins (haram > doubtful).
Halal entries are ignored on purpose: 'halal' decisions stay with the SVM / E-code table.
"""
import csv
import logging
import re
from pathlib import Path
from typing import List, NamedTuple, Optional

from .status import DOUBTFUL, HALAL, NON_HALAL, normalize_status

logger = logging.getLogger(__name__)
_SEVERITY = {DOUBTFUL: 1, NON_HALAL: 2}


class Rule(NamedTuple):
    term: str
    status: str
    pattern: "re.Pattern"
    note: str


def _norm(text: str) -> str:
    """Lowercase and turn any punctuation into single spaces ('L-Cysteine' -> 'l cysteine')."""
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _compile(term: str):
    # whole-word match, optional plural: 'gelatin' matches 'gelatin' / 'gelatins' but not 'gelatinous'
    return re.compile(r"(?<![a-z0-9])" + re.escape(_norm(term)) + r"(?:s|es)?(?![a-z0-9])")


def load_rules(path) -> List[Rule]:
    p = Path(path)
    if not p.is_file():
        logger.warning("Ingredient reference file not found (%s); keyword rules are disabled", p)
        return []
    rules: List[Rule] = []
    with p.open(newline="", encoding="utf-8-sig") as f:
        for line_no, row in enumerate(csv.DictReader(f), start=2):
            term = (row.get("term") or "").strip().lower()
            if not term:
                continue
            status = normalize_status(row.get("status"))
            if status not in _SEVERITY:
                logger.warning("%s line %d ignored: status must be 'haram' or 'doubtful'", p.name, line_no)
                continue
            rules.append(Rule(term, status, _compile(term), (row.get("note") or "").strip()))
    return rules


def load_known_halal(path) -> List[Rule]:
    """reference/known_halal.csv (term,note): common plant / dairy / mineral / synthetic ingredients that are
    halal by nature, so they never depend on the SVM. Draft list: needs supervisor approval."""
    p = Path(path)
    if not p.is_file():
        logger.warning("Known-halal list not found (%s); every non-reference ingredient goes to the SVM", p)
        return []
    with p.open(newline="", encoding="utf-8-sig") as f:
        terms = {(row.get("term") or "").strip().lower(): (row.get("note") or "").strip() for row in csv.DictReader(f)}
    # longest first, so "skimmed milk powder" is preferred over "milk"
    return [Rule(t, HALAL, _compile(t), n) for t, n in sorted(terms.items(), key=lambda kv: -len(kv[0])) if t]


def match_known_halal(ingredient: str, terms: List[Rule], max_extra_words: int = 3) -> Optional[Rule]:
    """A known-halal term plus at most a few describing words ('iodized table salt', 'partially skimmed milk').
    Longer text is probably several items glued together, so it is NOT trusted as halal.
    Call this only AFTER the haram/doubtful keyword check, which must always win."""
    text = _norm(ingredient)
    for rule in terms:
        m = rule.pattern.search(text)
        if m and len((text[: m.start()] + " " + text[m.end():]).split()) <= max_extra_words:
            return rule
    return None


def match_reference(ingredient: str, rules: List[Rule]) -> Optional[Rule]:
    text = _norm(ingredient)
    best: Optional[Rule] = None
    for rule in rules:
        if rule.pattern.search(text) and (best is None or _SEVERITY[rule.status] > _SEVERITY[best.status]):
            best = rule
    return best
