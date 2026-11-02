import unittest
from workflow.evaluation import evaluate_image, expected_from_folder, summarize
from workflow.recommendation import SYSTEM_PROMPT


def classify(statuses):
    return lambda ings: [{"ingredient": i, "status": s, "source": "svm"} for i, s in zip(ings, statuses)]


class EvaluationTests(unittest.TestCase):
    def test_folder_names(self):
        self.assertEqual(expected_from_folder("HALAL"), "Halal")
        self.assertEqual(expected_from_folder("NON-HALAL"), "Non-Halal")
        self.assertEqual(expected_from_folder("non_halal"), "Non-Halal")
        self.assertEqual(expected_from_folder("DOUBTFUL"), "Doubtful")
        self.assertIsNone(expected_from_folder("misc"))

    def run_one(self, expected, statuses, ocr=lambda p: "thai"):
        return evaluate_image("x.jpg", expected, ocr, lambda raw: ("en", ["a", "b"]), classify(statuses))

    def test_match_and_mismatch(self):
        ok = self.run_one("Doubtful", ["Halal", "Doubtful"])
        self.assertEqual((ok["predicted"], ok["match"], ok["doubtful"]), ("Doubtful", "True", "b"))
        bad = self.run_one("Doubtful", ["Halal", "Halal"])
        self.assertEqual((bad["predicted"], bad["match"]), ("Halal", "False"))
        self.assertIn("a [Halal/svm]", bad["detail"])

    def test_raw_and_translated_text_kept(self):
        row = self.run_one("Halal", ["Halal", "Halal"])
        self.assertEqual((row["raw_ocr"], row["translated"]), ("thai", "en"))
        failed = evaluate_image("x.jpg", "Halal", lambda p: "thai", lambda raw: ("en", []), classify([]))
        self.assertEqual(failed["raw_ocr"], "thai")             # kept even when a later stage fails
        self.assertTrue(failed["error"])

    def test_confidence_in_detail(self):
        row = evaluate_image("x.jpg", "Halal", lambda p: "thai", lambda raw: ("en", ["salt"]),
                             lambda ings: [{"ingredient": "salt", "status": "Doubtful",
                                            "source": "svm_low_confidence", "confidence": 41.5}])
        self.assertEqual(row["detail"], "salt [Doubtful/svm_low_confidence 41.5]")

    def test_errors_do_not_stop_the_batch(self):
        def boom(p): raise RuntimeError("ocr down")
        row = self.run_one("Halal", ["Halal", "Halal"], ocr=boom)
        self.assertIn("ocr down", row["error"])
        self.assertEqual(row["predicted"], "")

    def test_summary(self):
        rows = [self.run_one("Doubtful", ["Halal", "Doubtful"]), self.run_one("Halal", ["Halal", "Halal"]),
                self.run_one("Halal", ["Halal", "Halal"], ocr=lambda p: "")]
        s = summarize(rows)
        self.assertEqual((s["images"], s["errors"], s["correct"]), (3, 1, 2))
        self.assertAlmostEqual(s["doubtful_ingredient_rate"], 1 / 4)
        self.assertEqual(s["confusion"][("Halal", "Halal")], 1)


class PromptTests(unittest.TestCase):
    def test_prompt_forbids_certification_claims(self):
        self.assertIn("Never state or imply that the product is halal-certified", SYSTEM_PROMPT)


if __name__ == "__main__":
    unittest.main()
