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

from .status import DOUBTFUL, NON_HALAL, normalize_status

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


def match_reference(ingredient: str, rules: List[Rule]) -> Optional[Rule]:
    text = _norm(ingredient)
    best: Optional[Rule] = None
    for rule in rules:
        if rule.pattern.search(text) and (best is None or _SEVERITY[rule.status] > _SEVERITY[best.status]):
            best = rule
    return best
