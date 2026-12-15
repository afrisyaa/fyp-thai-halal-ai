"""Routing rules as pure functions. These ARE the business rules; no LLM is involved in any decision."""
from .status import DOUBTFUL, HALAL, NON_HALAL


def is_eligible_for_analysis(state) -> bool:
    """True only for Halal products, or Doubtful products a staff member approved."""
    assessed = state.get("assessed_status")
    if assessed == HALAL:
        return True
    if assessed == DOUBTFUL:
        return (state.get("verification") or {}).get("decision") == "Approved"
    return False


def route_after_assessment(state) -> str:
    if state.get("error"):
        return "fail"
    status = state.get("assessed_status")
    if status == HALAL:
        return "categorize"
    if status == NON_HALAL:
        return "reject_non_halal"
    if status == DOUBTFUL:
        return "open_verification"
    return "fail"  # unknown status: stop rather than guess


def route_after_decision(state) -> str:
    if state.get("error"):
        return "fail"
    decision = (state.get("verification") or {}).get("decision")
    if decision == "Approved":
        return "categorize"
    if decision == "Rejected":
        return "reject_after_review"
    return "fail"


def ok_or_fail(next_node: str):
    """Build a router: go to next_node unless a previous node recorded an error."""
    def _route(state) -> str:
        return "fail" if state.get("error") else next_node
    return _route
