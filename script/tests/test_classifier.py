"""make_classifier with a tiny fake halal_svm (the real one trains on 40k rows at import time)."""
import os
import sys
import tempfile
import types
import unittest
from types import SimpleNamespace

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

from workflow.adapters import is_ecode, make_classifier
from workflow.extraction import OUTSIDE_TAG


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
        self.dir = tempfile.TemporaryDirectory()
        rules = os.path.join(self.dir.name, "rules.csv")
        known = os.path.join(self.dir.name, "known.csv")
        with open(rules, "w", encoding="utf-8") as f:
            f.write("term,status,note\nlard,haram,\nemulsifier,doubtful,\n")
        with open(known, "w", encoding="utf-8") as f:
            f.write("term,note\nsalt,\nmilk,\nskimmed milk powder,\nyeast,\n")
        settings = SimpleNamespace(halal_confidence_threshold=0.0, ingredient_reference_path=rules,
                                   known_halal_path=known)
        self.classify = make_classifier(settings)

    def tearDown(self):
        self.dir.cleanup()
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

    def test_outside_list_haram_capped_at_doubtful(self):
        # OCR has invented text outside the list ("pork pieces 9%" on a milk drink): staff check, no auto-reject
        r = self.one(f"lard {OUTSIDE_TAG}")
        self.assertEqual((r["status"], r["source"]), ("Doubtful", "outside_list:keyword:lard"))

    def test_thai_text_and_product_name_haram_still_reject(self):
        from workflow.extraction import NAME_TAG, THAI_TAG
        self.assertEqual(self.one(f"lard {THAI_TAG}")["status"], "Non-Halal")
        self.assertEqual(self.one(f"lard {NAME_TAG}")["status"], "Non-Halal")
        self.assertEqual(self.one(f"INS 330 {OUTSIDE_TAG}")["status"], "Halal")

    def test_keyword_haram_still_rejects(self):
        self.assertEqual((self.one("lard")["status"], self.one("lard")["source"]), ("Non-Halal", "keyword:lard"))

    def test_svm_alone_cannot_reject(self):
        # decision A revised: an SVM 'haram' goes to staff as Doubtful
        r = self.one("pork")
        self.assertEqual((r["status"], r["source"]), ("Doubtful", "svm_haram_unconfirmed"))

    def test_known_halal_skips_svm(self):
        for ing, term in (("yeast", "yeast"), ("iodized table salt", "salt"),
                          ("partially skimmed milk", "milk"), ("skimmed milk powder", "skimmed milk powder")):
            r = self.one(ing)
            self.assertEqual((r["status"], r["source"]), ("Halal", f"known_halal:{term}"), ing)

    def test_animal_origin_guard(self):
        # the fake SVM learned nothing about chicken, but even an SVM "Halal" must not pass meat
        for ing, word in (("chicken meat", "meat"), ("beef extract", "beef"), ("pork sausage", "sausage")):
            r = self.one(ing)
            self.assertEqual((r["status"], r["source"]), ("Doubtful", f"risk_term:{word}"), ing)
        self.assertEqual(self.one("lard sausage")["status"], "Non-Halal")       # a haram keyword still comes first
        self.assertNotEqual(self.one("rice flour 451")["source"].split(":")[0], "risk_term")

    def test_missing_ingredient_list_blocks_halal(self):
        from workflow.extraction import NO_INGREDIENT_LIST
        r = self.one(NO_INGREDIENT_LIST)
        self.assertEqual((r["status"], r["source"]), ("Doubtful", "no_ingredient_list"))

    def test_known_halal_does_not_override_keywords_or_glued_lists(self):
        self.assertEqual(self.one("lard salt")["status"], "Non-Halal")           # haram keyword wins
        self.assertEqual(self.one("milk emulsifier")["source"], "keyword:emulsifier")
        glued = self.one("wheat flour palm oil soy sauce corn powder iodized table salt")
        self.assertFalse(glued["source"].startswith("known_halal"))           # too many other words


if __name__ == "__main__":
    unittest.main()
