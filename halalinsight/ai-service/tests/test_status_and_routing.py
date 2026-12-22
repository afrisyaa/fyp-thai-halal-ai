import unittest
from workflow.status import aggregate_status, normalize_status
from workflow.routing import (is_eligible_for_analysis, route_after_assessment, route_after_decision, ok_or_fail)


class StatusTests(unittest.TestCase):
    def test_normalize_known_labels(self):
        self.assertEqual(normalize_status("haram"), "Non-Halal")
        self.assertEqual(normalize_status(" HALAL "), "Halal")
        self.assertEqual(normalize_status("Non Halal"), "Non-Halal")

    def test_unknown_or_missing_label_is_never_halal(self):
        for raw in (None, "", "maybe", "approved", 3):
            self.assertEqual(normalize_status(raw), "Doubtful")

    def test_aggregate_rules(self):
        r = lambda *s: [{"status": x} for x in s]
        self.assertEqual(aggregate_status(r("halal", "halal")), "Halal")
        self.assertEqual(aggregate_status(r("halal", "doubtful")), "Doubtful")
        self.assertEqual(aggregate_status(r("halal", "doubtful", "haram")), "Non-Halal")

    def test_aggregate_empty_raises(self):
        with self.assertRaises(ValueError):
            aggregate_status([])


class RoutingTests(unittest.TestCase):
    def test_assessment_routes(self):
        self.assertEqual(route_after_assessment({"assessed_status": "Halal"}), "categorize")
        self.assertEqual(route_after_assessment({"assessed_status": "Non-Halal"}), "reject_non_halal")
        self.assertEqual(route_after_assessment({"assessed_status": "Doubtful"}), "open_verification")
        self.assertEqual(route_after_assessment({"assessed_status": "???"}), "fail")
        self.assertEqual(route_after_assessment({"assessed_status": "Halal", "error": "x"}), "fail")

    def test_decision_routes(self):
        self.assertEqual(route_after_decision({"verification": {"decision": "Approved"}}), "categorize")
        self.assertEqual(route_after_decision({"verification": {"decision": "Rejected"}}), "reject_after_review")
        self.assertEqual(route_after_decision({}), "fail")

    def test_eligibility(self):
        self.assertTrue(is_eligible_for_analysis({"assessed_status": "Halal"}))
        self.assertFalse(is_eligible_for_analysis({"assessed_status": "Non-Halal"}))
        self.assertFalse(is_eligible_for_analysis({"assessed_status": "Doubtful"}))              # pending
        self.assertFalse(is_eligible_for_analysis({"assessed_status": "Doubtful",
                                                   "verification": {"decision": "Rejected"}}))
        self.assertTrue(is_eligible_for_analysis({"assessed_status": "Doubtful",
                                                  "verification": {"decision": "Approved"}}))

    def test_ok_or_fail(self):
        self.assertEqual(ok_or_fail("next")({}), "next")
        self.assertEqual(ok_or_fail("next")({"error": "boom"}), "fail")


if __name__ == "__main__":
    unittest.main()
