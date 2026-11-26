"""Safety nets against haram -> halal (false negatives): keyword list, Thai cross-check, product name, denials."""
import unittest

from config import get_settings
from workflow.extraction import (NAME_TAG, OUTSIDE_TAG, THAI_TAG, extract_ingredient_section, name_scan,
                                 safety_scan, thai_cross_check, thai_terms)
from workflow.reference import load_rules, match_reference

RULES = load_rules(get_settings().ingredient_reference_path)


def match(text):
    m = match_reference(text, RULES)
    return (m.term, m.status) if m else None


class KeywordListTests(unittest.TestCase):
    def test_new_terms(self):
        self.assertEqual(match("smoked ham"), ("ham", "Non-Halal"))
        self.assertEqual(match("mirin"), ("mirin", "Non-Halal"))
        self.assertEqual(match("sake"), ("sake", "Non-Halal"))
        self.assertEqual(match("ethyl alcohol"), ("alcohol", "Doubtful"))
        self.assertEqual(match("ethanol"), ("ethanol", "Doubtful"))

    def test_wine_vinegar_is_doubtful_but_wine_stays_haram(self):
        self.assertEqual(match("wine vinegar"), ("wine vinegar", "Doubtful"))
        self.assertEqual(match("rice wine vinegar"), ("wine vinegar", "Doubtful"))
        self.assertEqual(match("red wine"), ("wine", "Non-Halal"))
        self.assertEqual(match("wine vinegar, cooking wine"), ("wine", "Non-Halal"))   # real wine elsewhere

    def test_no_false_matches(self):
        for text in ("graham cracker", "hamburger bun", "sugar alcohol", "sugar alcohols (maltitol)"):
            self.assertIsNone(match(text), text)


class DenialTests(unittest.TestCase):
    def test_thai_denials_are_skipped(self):
        self.assertEqual(thai_terms("ไม่มีหมู ไม่ใส่แอลกอฮอล์"), [])
        self.assertEqual(thai_terms("ปราศจากน้ำมันหมู"), [])
        self.assertEqual(thai_terms("หมูสับ 20%"), ["pork"])
        self.assertEqual(thai_terms("ไม่มีหมู แต่มีแฮม"), ["ham"])

    def test_english_denials_are_skipped(self):
        self.assertEqual(name_scan("No Pork Chicken Sausage", RULES), [])
        self.assertEqual(name_scan("Pork-free Dumplings", RULES), [])
        self.assertEqual(name_scan("Pork Burger", RULES), [f"pork {NAME_TAG}"])


class ThaiCrossCheckTests(unittest.TestCase):
    def test_pork_lost_in_translation_is_added(self):
        # the translator turned หมูสับ into "minced meat": the Thai text still says pork
        self.assertEqual(thai_cross_check("แป้งสาลี, หมูสับ 20%", ["wheat flour", "minced meat"], RULES),
                         [f"pork {THAI_TAG}"])

    def test_nothing_added_when_translation_kept_it(self):
        self.assertEqual(thai_cross_check("แป้งสาลี, หมูสับ 20%", ["wheat flour", "minced pork"], RULES), [])

    def test_group_word_is_not_pork(self):
        self.assertEqual(thai_cross_check("วิตามินบีหมู่", ["vitamin b group"], RULES), [])


class ProductNameTests(unittest.TestCase):
    def test_haram_names(self):
        self.assertEqual(name_scan("Leo Beer", RULES), [f"beer {NAME_TAG}"])
        self.assertEqual(name_scan("เบอร์เกอร์หมูปิ้ง", RULES), [f"pork {NAME_TAG}"])
        self.assertEqual(name_scan("กุนเชียงไก่", RULES), [])                  # chicken Chinese sausage
        self.assertEqual(name_scan("", RULES), [])
        self.assertEqual(name_scan("Crispy Cereal Drink", RULES), [])


class OutsideTextTests(unittest.TestCase):
    def test_only_text_outside_the_list_is_scanned(self):
        label = "ส่วนประกอบ: แป้งสาลี, หมูสับ\nข้อมูลสำหรับผู้แพ้อาหาร: มีนม"
        e = extract_ingredient_section(label)
        self.assertNotIn("หมู", e.outside)                         # pork is in the list, not outside
        self.assertEqual(safety_scan(e.outside, e.text, RULES), [])

    def test_allergen_pork_found_outside(self):
        e = extract_ingredient_section("ส่วนประกอบ: แป้งสาลี\nข้อมูลสำหรับผู้แพ้อาหาร: อาจมีหมู")
        self.assertEqual(safety_scan(e.outside, e.text, RULES), [f"pork {OUTSIDE_TAG}"])


if __name__ == "__main__":
    unittest.main()
