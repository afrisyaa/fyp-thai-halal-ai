"""Node-level tests: run the real node functions with fakes, applying partial updates by hand.
These verify node logic and the safety guards; tests/test_graph.py verifies the LangGraph wiring."""
import unittest
from tests.fakes import BASE_STATE, FakeRepo, fake_recommender, make_services
from workflow.nodes import build_nodes
from workflow.routing import route_after_assessment, route_after_decision


def step(nodes, name, state):
    state.update(nodes[name](state))
    return state


def run_until_routing(nodes, state):
    for n in ("ocr", "process_text", "assess_halal", "save_assessment"):
        step(nodes, n, state)
    return route_after_assessment(state)


def run_eligible_tail(nodes, state):
    for n in ("categorize", "market", "recommend", "save_results"):
        step(nodes, n, state)


class NodeTests(unittest.TestCase):
    def build(self, statuses, repo=None, **kw):
        svc, calls = make_services(statuses, **kw)
        repo = repo or FakeRepo()
        return build_nodes(svc, repo, fake_recommender), repo, calls

    def test_halal_runs_everything_and_saves(self):
        nodes, repo, calls = self.build(["halal", "halal"])
        state = dict(BASE_STATE)
        self.assertEqual(run_until_routing(nodes, state), "categorize")
        run_eligible_tail(nodes, state)
        self.assertEqual(state["assessed_status"], "Halal")
        self.assertIn("market", calls.log)
        self.assertEqual(repo.names()[-1], "save_analysis")
        self.assertNotIn("error", state)

    def test_non_halal_never_reaches_market_or_recommendation(self):
        nodes, repo, calls = self.build(["halal", "haram"])
        state = dict(BASE_STATE)
        self.assertEqual(run_until_routing(nodes, state), "reject_non_halal")
        step(nodes, "reject_non_halal", state)
        self.assertNotIn("categorize", calls.log)
        self.assertNotIn("market", calls.log)
        self.assertIn(("set_workflow_status", (1, "Rejected Non-Halal")), repo.calls)
        self.assertNotIn("save_analysis", repo.names())
        self.assertEqual(state["assessed_status"], "Non-Halal")

    def test_downstream_stages_refuse_non_halal_even_if_called_directly(self):
        nodes, repo, calls = self.build(["haram"])
        state = dict(BASE_STATE)
        run_until_routing(nodes, state)
        for stage in ("categorize", "market", "recommend", "save_results"):
            out = nodes[stage](state)
            self.assertIn("NotEligibleError", out["error"], stage)
        self.assertNotIn("market", calls.log)
        self.assertNotIn("save_analysis", repo.names())

    def test_doubtful_opens_pending_and_does_not_analyse(self):
        nodes, repo, calls = self.build(["halal", "doubtful"])
        state = dict(BASE_STATE)
        self.assertEqual(run_until_routing(nodes, state), "open_verification")
        step(nodes, "open_verification", state)
        self.assertIn("open_verification", repo.names())
        self.assertEqual(nodes["categorize"](state)["failed_stage"], "categorize")   # pending => refused
        self.assertNotIn("market", calls.log)
        self.assertEqual(state["assessed_status"], "Doubtful")

    def _resume(self, decision, repo=None, statuses=("doubtful",)):
        nodes, repo, calls = self.build(list(statuses), repo=repo)
        state = dict(BASE_STATE)
        run_until_routing(nodes, state)
        step(nodes, "open_verification", state)
        state["verification"] = {"decision": decision, "staff_id": 2, "remarks": "ok"}  # what await_staff returns
        step(nodes, "record_decision", state)
        return nodes, repo, calls, state

    def test_doubtful_approved_continues_and_keeps_original_status(self):
        nodes, repo, calls, state = self._resume("Approved")
        self.assertEqual(route_after_decision(state), "categorize")
        run_eligible_tail(nodes, state)
        self.assertEqual(state["assessed_status"], "Doubtful")           # original classification preserved
        self.assertEqual(calls.log.count("ocr"), 1)                      # earlier work not repeated
        self.assertIn("save_analysis", repo.names())

    def test_doubtful_rejected_stops(self):
        nodes, repo, calls, state = self._resume("Rejected")
        self.assertEqual(route_after_decision(state), "reject_after_review")
        step(nodes, "reject_after_review", state)
        self.assertNotIn("market", calls.log)
        self.assertNotIn("save_analysis", repo.names())

    def test_repeated_resume_cannot_flip_stored_decision(self):
        repo = FakeRepo(); repo.stored_decision = "Rejected"             # a decision already exists
        nodes, repo, calls, state = self._resume("Approved", repo=repo)
        self.assertEqual(state["verification"]["decision"], "Rejected")  # DB value wins
        self.assertEqual(route_after_decision(state), "reject_after_review")

    def test_ocr_failure_is_captured_not_raised(self):
        nodes, repo, calls = self.build(["halal"], ocr_exc=FileNotFoundError("no file"))
        out = nodes["ocr"](dict(BASE_STATE))
        self.assertEqual(out["failed_stage"], "ocr")
        self.assertIn("no file", out["error"])

    def test_empty_ocr_text_is_failure(self):
        nodes, _, _ = self.build(["halal"], ocr_text="   ")
        self.assertEqual(nodes["ocr"](dict(BASE_STATE))["failed_stage"], "ocr")

    def test_classifier_failure_captured(self):
        nodes, _, _ = self.build(["halal"], classify_exc=RuntimeError("svm broke"))
        state = dict(BASE_STATE, raw_ocr_text="t", ingredients=["a"])
        self.assertEqual(nodes["assess_halal"](state)["failed_stage"], "assess_halal")

    def test_category_and_market_failures_captured(self):
        state = dict(BASE_STATE, assessed_status="Halal", ingredients=["a"], category="Snacks")
        nodes, _, _ = self.build(["halal"], category_exc=ValueError("unknown category"))
        self.assertEqual(nodes["categorize"](state)["failed_stage"], "categorize")
        nodes, _, _ = self.build(["halal"], market_exc=ValueError("no data"))
        self.assertEqual(nodes["market"](state)["failed_stage"], "market")

    def test_db_failure_captured_and_fail_node_records(self):
        nodes, repo, _ = self.build(["halal"], repo=FakeRepo(fail_on="save_assessment"))
        state = dict(BASE_STATE, raw_ocr_text="t", translated_text="e", ingredients=["a"],
                     ingredient_results=[{"ingredient": "a", "status": "Halal", "confidence": 90}],
                     assessed_status="Halal")
        out = nodes["save_assessment"](state)
        self.assertEqual(out["failed_stage"], "save_assessment")
        repo.fail_on = None
        state.update(out)
        nodes["fail"](state)
        self.assertIn("mark_failed", repo.names())

    def test_fail_node_survives_db_outage(self):
        nodes, repo, _ = self.build(["halal"], repo=FakeRepo(fail_on="mark_failed"))
        out = nodes["fail"](dict(BASE_STATE, error="x", failed_stage="ocr"))   # must not raise
        self.assertIn("failed", out["outcome"])

    def test_no_ingredients_is_failure(self):
        nodes, _, _ = self.build([])
        out = nodes["process_text"](dict(BASE_STATE, raw_ocr_text="t"))
        self.assertEqual(out["failed_stage"], "process_text")


if __name__ == "__main__":
    unittest.main()
