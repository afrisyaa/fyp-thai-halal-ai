"""make_classifier with a tiny fake halal_svm (the real one trains on 40k rows at import time)."""
import sys
import types
import unittest
from types import SimpleNamespace

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

from workflow.adapters import is_ecode, make_classifier


def fake_halal_svm():
    # the SVM learns "451" / "150d" as Halal, so these tests fail if a code ever reaches it
    model = Pipeline([("tfidf", TfidfVectorizer()), ("svm", LinearSVC())])
    model.fit(["sugar salt 451 150d", "rice flour 451", "pork lard", "bacon pork"],
              ["halal", "halal", "haram", "haram"])
    return types.SimpleNamespace(model=model, ecode_dict={"E100": "doubtful", "E471": "doubtful",
                                                          "E330": "halal"})


class ClassifierTests(unittest.TestCase):
    def setUp(self):
        self._saved = sys.modules.get("halal_svm")
        sys.modules["halal_svm"] = fake_halal_svm()
        settings = SimpleNamespace(halal_confidence_threshold=0.0, ingredient_reference_path="missing.csv")
        self.classify = make_classifier(settings)

    def tearDown(self):
        if self._saved is None:
            sys.modules.pop("halal_svm", None)
        else:
            sys.modules["halal_svm"] = self._saved

    def one(self, ingredient):
        return self.classify([ingredient])[0]

    def test_is_ecode(self):
        for code in ("INS 451", "ins451", "E-150d", "e1442", " E 330 "):
            self.assertTrue(is_ecode(code), code)
        for text in ("sugar", "ins 45", "e12345", "vitamin e 300", "disodium 5 ribonucleotides"):
            self.assertFalse(is_ecode(text), text)

    def test_known_code_uses_reference(self):
        self.assertEqual((self.one("INS 330")["status"], self.one("INS 330")["source"]), ("Halal", "reference"))
        self.assertEqual(self.one("e471")["status"], "Doubtful")

    def test_unknown_code_is_doubtful_not_svm(self):
        for code in ("INS 451", "E150d", "ins 501"):
            r = self.one(code)
            self.assertEqual((r["status"], r["source"], r["confidence"]),
                             ("Doubtful", "ecode_not_in_reference", 0.0), code)

    def test_plain_ingredients_still_reach_svm(self):
        self.assertEqual(self.one("pork")["source"], "svm")
        self.assertEqual(self.one("pork")["status"], "Non-Halal")   # decision A: SVM haram stays Non-Halal


if __name__ == "__main__":
    unittest.main()
