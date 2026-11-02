"""Pure functions for halal status vocabulary. No ML / DB / LangChain imports, so they are easy to test."""
from typing import Iterable, Mapping

HALAL = "Halal"
NON_HALAL = "Non-Halal"
DOUBTFUL = "Doubtful"

# Anything not listed here becomes DOUBTFUL. An unknown label must never silently count as Halal.
_ALIASES = {
    "halal": HALAL,
    "haram": NON_HALAL,
    "non-halal": NON_HALAL,
    "nonhalal": NON_HALAL,
    "not-halal": NON_HALAL,
    "doubtful": DOUBTFUL,
    "syubhah": DOUBTFUL,
    "mushbooh": DOUBTFUL,
}


def normalize_status(raw) -> str:
    """Map any label (SVM output, E-code CSV value) onto the three DB ENUM values."""
    if raw is None:
        return DOUBTFUL
    key = str(raw).strip().lower().replace("_", "-").replace(" ", "-")
    return _ALIASES.get(key, DOUBTFUL)


def aggregate_status(results: Iterable[Mapping]) -> str:
    """Product status from ingredient results: any Non-Halal wins, then any Doubtful, else Halal."""
    statuses = [normalize_status(r.get("status")) for r in results]
    if not statuses:
        raise ValueError("Cannot assess a product with no ingredients")
    if NON_HALAL in statuses:
        return NON_HALAL
    if DOUBTFUL in statuses:
        return DOUBTFUL
    return HALAL
