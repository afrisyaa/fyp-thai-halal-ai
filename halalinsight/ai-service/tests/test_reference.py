import os
import tempfile
import unittest

from workflow.reference import load_rules, match_reference

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REAL = os.path.join(HERE, "reference", "ingredient_reference.csv")


def rules_from(text):
    with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as f:
        f.write(text)
    try:
        return load_rules(f.name)
    finally:
        os.unlink(f.name)


class ReferenceTests(unittest.TestCase):
    def setUp(self):
        self.rules = load_rules(REAL)

    def status(self, text):
        m = match_reference(text, self.rules)
        return m.status if m else None

    def test_starter_file_loads(self):
        self.assertGreater(len(self.rules), 10)

    def test_doubtful_terms(self):
        for t in ("gelatin", "beef gelatin", "Gelatine", "emulsifier", "emulsifiers", "L-Cysteine", "animal fat"):
            self.assertEqual(self.status(t), "Doubtful", t)

    def test_haram_terms(self):
        for t in ("pork fat", "lard", "red wine", "carmine"):
            self.assertEqual(self.status(t), "Non-Halal", t)

    def test_punctuation_ignored(self):
        for t in ("l cysteine", "L-Cysteine", "mono diglycerides", "monoglycerides"):
            self.assertEqual(self.status(t), "Doubtful", t)

    def test_haram_beats_doubtful(self):
        self.assertEqual(self.status("pork gelatin"), "Non-Halal")

    def test_whole_word_only(self):
        for t in ("sugar", "hamburger bun", "pigment", "rumble", "brewer yeast", "gelatinous starch"):
            self.assertIsNone(self.status(t), t)

    def test_missing_file_disables_rules_safely(self):
        self.assertEqual(load_rules("does_not_exist.csv"), [])

    def test_halal_rows_and_blank_terms_ignored(self):
        rules = rules_from("term,status,note\nsugar,halal,x\n,doubtful,blank\ngelatin,doubtful,ok\n")
        self.assertEqual([r.term for r in rules], ["gelatin"])


if __name__ == "__main__":
    unittest.main()
