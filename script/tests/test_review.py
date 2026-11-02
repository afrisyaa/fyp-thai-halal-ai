import os
import unittest

from config import get_settings
from workflow.api import HalalInsightService, explain_source
from workflow.reference import load_known_halal


class ExplainTests(unittest.TestCase):
    def test_reasons(self):
        self.assertIn("ML model predicted haram", explain_source("svm_haram_unconfirmed"))
        self.assertIn("'gelatin'", explain_source("keyword:gelatin"))
        self.assertIn("outside the ingredient list", explain_source("outside_list:keyword:lard"))
        self.assertIn("No reason recorded", explain_source(None))
        self.assertEqual(explain_source("something_new"), "something_new")


class FakeRepo:
    def get_product_summary(self, pid):
        return {"product_id": pid, "overall_status": "Doubtful"}

    def get_doubtful_ingredients(self, pid):
        return [{"ingredient_name": "yeast", "confidence_score": 100.0, "evidence_source": "svm_haram_unconfirmed"}]


class ReviewTests(unittest.TestCase):
    def test_review_shows_reason(self):
        out = HalalInsightService(graph=None, repo=FakeRepo()).review_details(7)
        self.assertEqual(out["product_id"], 7)
        self.assertIn("ML model predicted haram", out["doubtful_ingredients"][0]["reason"])


class KnownHalalFileTests(unittest.TestCase):
    def test_shipped_list_loads_longest_first(self):
        terms = load_known_halal(get_settings().known_halal_path)
        self.assertGreater(len(terms), 30)
        names = [t.term for t in terms]
        self.assertLess(names.index("skimmed milk powder"), names.index("milk"))

    def test_missing_file_is_safe(self):
        self.assertEqual(load_known_halal(os.path.join("nope", "missing.csv")), [])


if __name__ == "__main__":
    unittest.main()
