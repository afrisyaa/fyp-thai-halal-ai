"""Service layer a future web app (Flask/FastAPI/Django) can call. The database is the source of truth
for what is returned; the checkpoint store only holds the paused graph state."""
import hashlib
from pathlib import Path
from typing import Any, Dict, List, Optional

_REASONS = {
    "svm_haram_unconfirmed": "The ML model predicted haram, but no reference list confirms it. Please check.",
    "svm_low_confidence": "The ML model was not confident about this ingredient.",
    "no_known_terms": "The ingredient name is not recognised (may be OCR/translation noise).",
    "ecode_not_in_reference": "This E/INS code is not in the E-code reference table.",
    "reference": "The E-code reference table lists this code as doubtful.",
    "llm_cleared": "The AI reviewer found no haram source; see its explanation.",
    "no_ingredient_list": ("No ingredient list was found on the photo (it may show only the nutrition table "
                           "or the front of the pack). Ask the distributor for a clear photo of the ingredients."),
}


def explain_source(source: Optional[str]) -> str:
    """Plain-language reason for staff, from ingredient_results.evidence_source."""
    if not source:
        return "No reason recorded (assessed before evidence tracking was added)."
    if source.startswith("thai_text:"):
        return ("Found in the original Thai text of the ingredient list but missing from the English translation. "
                + explain_source(source.split(":", 1)[1]))
    if source.startswith("product_name:"):
        return "Found in the product name. " + explain_source(source.split(":", 1)[1])
    if source.startswith("outside_list:"):
        return ("Found outside the ingredient list (e.g. allergen or marketing text); check the label context. "
                + explain_source(source.split(":", 1)[1]))
    if source.startswith("llm_raised:"):
        return (f"The AI reviewer found a possible {source.split(':', 1)[1].replace('_', ' ')} source; "
                "see its explanation.")
    if source.startswith("risk_term:"):
        return (f"Contains '{source.split(':', 1)[1]}' (animal origin); halal slaughter cannot be confirmed "
                "from the label.")
    if source.startswith("keyword:"):
        return f"Matches '{source.split(':', 1)[1]}' in the reference list; its origin must be verified."
    return _REASONS.get(source, source)


class HalalInsightService:
    def __init__(self, graph, repo):
        self.graph = graph
        self.repo = repo

    @staticmethod
    def _cfg(thread_id: str) -> Dict[str, Any]:
        return {"configurable": {"thread_id": thread_id}}

    def submit_product(self, distributor_id: int, product_name: str, image_path: str) -> Dict[str, Any]:
        name = (product_name or "").strip()
        if not name or len(name) > 200:
            raise ValueError("Product name is required (max 200 characters)")
        if self.repo.get_user_role(distributor_id) != "Distributor":
            raise PermissionError("Only a user with the Distributor role can submit products")
        path = Path(image_path)
        if not path.is_file():
            raise FileNotFoundError(f"Image not found: {image_path}")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()

        info = self.repo.create_or_get_product(distributor_id, name, str(path), digest)
        pid = info["product_id"]
        if not info["created"]:
            if info["workflow_status"] != "Failed":
                # duplicate submission: do NOT run the workflow twice
                return {"duplicate": True, **self.repo.get_product_summary(pid)}
            thread_id = self.repo.start_new_attempt(pid)         # retry a failed run
        else:
            thread_id = info["thread_id"]
            self.repo.set_workflow_status(pid, "Processing")

        initial = {"product_id": pid, "distributor_id": distributor_id,
                   "product_name": name, "image_path": str(path)}
        try:
            self.graph.invoke(initial, self._cfg(thread_id))
        except Exception as exc:                                  # failure outside any guarded node
            self.repo.mark_failed(pid, "graph", f"{type(exc).__name__}: {exc}")
        return self.repo.get_product_summary(pid)

    def pending_verifications(self) -> List[Dict[str, Any]]:
        return self.repo.list_pending()

    def review_details(self, product_id: int) -> Dict[str, Any]:
        """What a staff member needs to see: original OCR text vs. processed result + doubtful ingredients
        with the reason each one is doubtful."""
        doubtful = [{**row, "reason": explain_source(row.get("evidence_source"))}
                    for row in self.repo.get_doubtful_ingredients(product_id)]
        return {**self.repo.get_product_summary(product_id), "doubtful_ingredients": doubtful}

    def submit_staff_decision(self, product_id: int, staff_id: int, decision: str, remarks: str = "") -> Dict[str, Any]:
        from langgraph.types import Command
        decision = (decision or "").strip().capitalize()
        if decision not in ("Approved", "Rejected"):
            raise ValueError("Decision must be 'Approved' or 'Rejected'")
        if self.repo.get_user_role(staff_id) not in ("Staff", "Admin"):
            raise PermissionError("Only Staff or Admin users can verify products")
        summary = self.repo.get_product_summary(product_id)
        if summary["workflow_status"] != "Awaiting Verification":
            raise ValueError(f"Product is not awaiting verification (status: {summary['workflow_status']})")
        thread_id = self.repo.get_thread_id(product_id)
        cfg = self._cfg(thread_id)
        if not self.graph.get_state(cfg).next:
            raise RuntimeError("No paused workflow found for this product (checkpoint missing)")
        try:
            self.graph.invoke(Command(resume={"decision": decision, "staff_id": staff_id, "remarks": remarks}), cfg)
        except Exception as exc:
            self.repo.mark_failed(product_id, "resume", f"{type(exc).__name__}: {exc}")
        return self.repo.get_product_summary(product_id)
