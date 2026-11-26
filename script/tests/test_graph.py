"""LangGraph wiring tests (interrupt / resume / routing). Requires: pip install langgraph.
Skipped automatically when langgraph is missing. NOT executed in the authoring sandbox."""
import unittest

try:
    from langgraph.checkpoint.memory import MemorySaver
    from langgraph.types import Command
    from workflow.graph import build_graph
    HAVE_LG = True
except ImportError:
    HAVE_LG = False

from tests.fakes import BASE_STATE, FakeRepo, fake_recommender, make_services


@unittest.skipUnless(HAVE_LG, "langgraph not installed")
class GraphTests(unittest.TestCase):
    def graph(self, statuses, **kw):
        svc, calls = make_services(statuses, **kw)
        repo = FakeRepo()
        return build_graph(svc, repo, fake_recommender, MemorySaver()), repo, calls

    @staticmethod
    def cfg(tid="t1"): return {"configurable": {"thread_id": tid}}

    def test_halal_runs_to_end(self):
        g, repo, calls = self.graph(["halal"])
        g.invoke(dict(BASE_STATE), self.cfg())
        self.assertIn("save_analysis", repo.names())
        self.assertFalse(g.get_state(self.cfg()).next)

    def test_non_halal_stops_before_market(self):
        g, repo, calls = self.graph(["haram"])
        g.invoke(dict(BASE_STATE), self.cfg())
        self.assertNotIn("market", calls.log)
        self.assertNotIn("save_analysis", repo.names())

    def test_doubtful_pauses_then_approve_resumes_without_repeating_ocr(self):
        g, repo, calls = self.graph(["doubtful"])
        g.invoke(dict(BASE_STATE), self.cfg())
        self.assertTrue(g.get_state(self.cfg()).next)                  # paused
        self.assertNotIn("market", calls.log)
        g.invoke(Command(resume={"decision": "Approved", "staff_id": 2, "remarks": ""}), self.cfg())
        self.assertIn("save_analysis", repo.names())
        self.assertEqual(calls.log.count("ocr"), 1)

    def test_doubtful_rejected_stops(self):
        g, repo, calls = self.graph(["doubtful"])
        g.invoke(dict(BASE_STATE), self.cfg())
        g.invoke(Command(resume={"decision": "Rejected", "staff_id": 2, "remarks": "no"}), self.cfg())
        self.assertNotIn("market", calls.log)
        self.assertNotIn("save_analysis", repo.names())

    def test_reasoner_can_settle_doubtful_before_routing(self):
        svc, calls = make_services(["doubtful"])
        svc.reason = lambda name, res: [{**r, "status": "Halal", "source": "llm_cleared"} for r in res]
        repo = FakeRepo()
        g = build_graph(svc, repo, fake_recommender, MemorySaver())
        g.invoke(dict(BASE_STATE), self.cfg())
        self.assertIn("save_analysis", repo.names())                    # went the Halal way, no pause
        self.assertNotIn("open_verification", repo.names())

    def test_broken_reasoner_keeps_rule_result(self):
        svc, calls = make_services(["doubtful"])
        def boom(name, res): raise RuntimeError("llm down")
        svc.reason = boom
        g, repo = build_graph(svc, FakeRepo(), fake_recommender, MemorySaver()), None
        g.invoke(dict(BASE_STATE), self.cfg())
        self.assertTrue(g.get_state(self.cfg()).next)                   # still paused for staff, not failed

    def test_ocr_failure_routes_to_fail(self):
        g, repo, calls = self.graph(["halal"], ocr_exc=RuntimeError("bad"))
        g.invoke(dict(BASE_STATE), self.cfg())
        self.assertIn("mark_failed", repo.names())
        self.assertNotIn("classify", calls.log)


if __name__ == "__main__":
    unittest.main()
