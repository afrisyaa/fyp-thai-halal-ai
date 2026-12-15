"""Tests the patched ocr_test.preprocess_ingredients. typhoon_ocr / deep_translator are stubbed
so the test runs without those packages or network access."""
import sys
import types
import unittest

for name, attr in (("typhoon_ocr", "ocr_document"), ("deep_translator", "GoogleTranslator")):
    if name not in sys.modules:
        mod = types.ModuleType(name); setattr(mod, attr, object); sys.modules[name] = mod

from ocr_test import preprocess_ingredients  # noqa: E402


class PreprocessTests(unittest.TestCase):
    def test_does_not_damage_words_containing_and(self):
        self.assertIn("sandwich", preprocess_ingredients("sandwich bread, sugar"))

    def test_keeps_ins_code_inside_brackets(self):
        out = preprocess_ingredients("acidity regulator (INS 330), sugar")
        self.assertIn("INS 330", out)

    def test_removes_integer_percentages(self):
        out = preprocess_ingredients("wheat flour 85%, sugar 1.6%")
        self.assertNotIn("%", out)
        self.assertNotIn("85", out)

    def test_dedupes_and_splits(self):
        self.assertEqual(preprocess_ingredients("sugar, salt, sugar"), "sugar, salt")


if __name__ == "__main__":
    unittest.main()


class RealLabelTests(unittest.TestCase):
    KOMBUCHA = ("Key Ingredients: Kombucha (made from oolong tea) 93.69%, sugar 5%, fructose 1%, "
                "acidity regulator (INS 330), sugar substitute (sucralose), produced using Lactobacillus "
                "paracasei microorganisms, 73-1-08050-6-0001 / Allergen Information: May contain milk products")

    def items(self, text):
        return [i.strip() for i in preprocess_ingredients(text).split(",")]

    def test_kombucha_label_gives_clean_ingredients(self):
        self.assertEqual(self.items(self.KOMBUCHA),
                         ["kombucha", "oolong tea", "sugar", "fructose", "INS 330", "sucralose",
                          "lactobacillus paracasei", "milk products"])

    def test_bracket_contents_are_kept_not_deleted(self):
        self.assertIn("pork", self.items("gelatin (made from pork), salt"))

    def test_registration_number_removed(self):
        self.assertNotIn("08050", preprocess_ingredients("sugar, 73-1-08050-6-0001"))

    def test_colon_separates_items(self):
        self.assertEqual(self.items("Ingredients: sugar, salt"), ["sugar", "salt"])


class TranslateRetryTests(unittest.TestCase):
    def _run(self, fail_times, call):
        """Run call(translate_text, TooManyRequests) with a fake translator that fails `fail_times` times."""
        import types
        from unittest import mock
        import ocr_test

        class TooManyRequests(Exception):
            pass

        fake_exc = types.ModuleType("deep_translator.exceptions")
        fake_exc.TooManyRequests = TooManyRequests
        fake_pkg = types.ModuleType("deep_translator")
        fake_pkg.__path__ = []                      # make it importable as a package
        fake_pkg.exceptions = fake_exc
        calls = {"n": 0}

        class FakeTranslator:
            def __init__(self, **kw): pass
            def translate(self, text):
                calls["n"] += 1
                if calls["n"] <= fail_times:
                    raise TooManyRequests()
                return "translated"

        with mock.patch.dict(sys.modules, {"deep_translator": fake_pkg,
                                           "deep_translator.exceptions": fake_exc}), \
             mock.patch.object(ocr_test, "GoogleTranslator", FakeTranslator), \
             mock.patch.object(ocr_test.time, "sleep") as sleep:
            result = call(ocr_test.translate_text, TooManyRequests)
        return calls, sleep, result

    def test_retries_then_succeeds(self):
        calls, sleep, result = self._run(2, lambda fn, exc: fn("x"))
        self.assertEqual(result, "translated")
        self.assertEqual(calls["n"], 3)
        self.assertEqual(sleep.call_count, 2)

    def test_gives_up_after_max_attempts(self):
        def call(fn, exc):
            with self.assertRaises(exc):
                fn("x", max_attempts=3)
        calls, sleep, _ = self._run(99, call)
        self.assertEqual(calls["n"], 3)
