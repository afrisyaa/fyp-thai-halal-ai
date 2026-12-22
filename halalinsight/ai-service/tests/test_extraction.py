"""Ingredient-section extraction, using snippets of real Typhoon OCR output from the evaluation labels."""
import re
import unittest

from workflow.extraction import OUTSIDE_TAG, collapse_repeats, extract_ingredient_section, normalize_ocr, safety_scan
from workflow.reference import Rule, _compile

RULES = [Rule("pork", "Non-Halal", _compile("pork"), ""), Rule("lard", "Non-Halal", _compile("lard"), ""),
         Rule("gelatin", "Doubtful", _compile("gelatin"), "")]

BREAD = ("ส่วนประกอบที่สำคัญ\nแป้งสาลี 63.0%, น้ำตาล 5.0%, วัตถุกันเสีย (INS 282), วัตถุเจือปนอาหาร (INS 300, INS 471) "
         "ข้อมูลสำหรับผู้แพ้อาหาร : มีแป้งสาลี นม และอาจมีไข่\n\nข้อแนะนำในการเก็บและบริโภค\n1. เก็บในที่แห้งและเย็น\n"
         "<figure>\nภาพแสดงสัญลักษณ์รีไซเคิล\n</figure>")


class SectionTests(unittest.TestCase):
    def test_cuts_between_heading_and_allergen_info(self):
        e = extract_ingredient_section(BREAD)
        self.assertTrue(e.found)
        self.assertTrue(e.text.startswith("แป้งสาลี 63.0%"))
        self.assertTrue(e.text.endswith("INS 471)"))
        self.assertNotIn("เก็บ", e.text)

    def test_heading_variants(self):
        for heading in ("ส่วนประกอบสำคัญ :", "ส่วนประกอบที่สำคัญโดยประมาณ", "ส่วนประกอบสำคัญโดยประมาณ",
                        "ส่วนผสมหลัก:", "Ingredients:"):
            e = extract_ingredient_section(f"ชื่อสินค้า\n{heading} น้ำนมโค 100%")
            self.assertEqual((e.found, e.text), (True, "น้ำนมโค 100%"), heading)

    def test_marketing_line_is_not_a_heading(self):
        e = extract_ingredient_section("เริ่มต้นวันใหม่\n* ส่วนผสม 7 อย่าง\n* ไม่ใส่วัตถุกันเสีย\nข้อมูลโภชนาการ")
        self.assertFalse(e.found)                     # whole text is used, as before

    def test_starter_culture_line_is_kept(self):
        # "ผลิตโดยใช้เชื้อ..." = "made using cultures": part of the list, not the manufacturer section
        e = extract_ingredient_section("ส่วนประกอบที่สำคัญ\nน้ำนมโค 97%\nผลิตโดยใช้เชื้อแล็กโทบาซิลลัส\nผลิตโดย บริษัท ก จำกัด")
        self.assertIn("แล็กโทบาซิลลัส", e.text)
        self.assertNotIn("บริษัท", e.text)

    def test_lines_and_bullets_become_separate_items(self):
        yogurt = extract_ingredient_section("ส่วนประกอบที่สำคัญ\nน้ำนมโคพร่องมันเนย 97%\nนมผงขาดมันเนย 3%")
        self.assertEqual(yogurt.text, "น้ำนมโคพร่องมันเนย 97%, นมผงขาดมันเนย 3%")
        noodles = extract_ingredient_section("ส่วนประกอบที่สำคัญโดยประมาณ\n*   แป้งสาลี 68.7%\n*   น้ำมันปาล์ม 19.1%")
        self.assertEqual(noodles.text, "แป้งสาลี 68.7%, น้ำมันปาล์ม 19.1%")

    def test_heading_with_nothing_after_it_is_ignored(self):
        self.assertFalse(extract_ingredient_section("ส่วนประกอบ : \nข้อมูลโภชนาการ พลังงาน 80").found)


class OcrCleanupTests(unittest.TestCase):
    def test_table_cells_become_separate_items(self):
        raw = "<table><tr><td>น้ำเต้าหู้คั้นสด</td><td>98%</td></tr><tr><td>น้ำตาลทราย</td><td>2%</td></tr></table>"
        cleaned = re.sub(r"<.*?>", "", normalize_ocr(raw))      # opening tags go later, in clean_text
        self.assertEqual(cleaned, "น้ำเต้าหู้คั้นสด, 98%, \nน้ำตาลทราย, 2%, \n")

    def test_figure_descriptions_dropped(self):
        self.assertNotIn("โลโก้", normalize_ocr("นม 100%\n<figure>\nภาพแสดงโลโก้วงกลม\n</figure>"))

    def test_ocr_loop_collapsed(self):
        text, changed = collapse_repeats("ชาด 100%, " + "น้ำตาล 1.5%, น้ำเปล่า 1.5%, " * 200)
        self.assertTrue(changed)
        self.assertLess(len(text), 60)
        self.assertEqual(collapse_repeats("น้ำตาล 5%, เกลือ 1%")[1], False)


class SafetyScanTests(unittest.TestCase):
    def scan(self, full):
        e = extract_ingredient_section(full)
        return safety_scan(e.outside, e.text, RULES)

    def test_haram_term_outside_section_is_reported(self):
        found = self.scan("ส่วนประกอบ: แป้งสาลี, น้ำตาล\nข้อมูลสำหรับผู้แพ้อาหาร: อาจมีหมูและน้ำมันหมู")
        self.assertEqual(found, [f"lard {OUTSIDE_TAG}", f"pork {OUTSIDE_TAG}"])

    def test_english_haram_term_and_code_outside(self):
        found = self.scan("ส่วนประกอบ: แป้ง\nAllergen: may contain pork. Food additive INS 120")
        self.assertEqual(found, [f"pork {OUTSIDE_TAG}", f"INS 120 {OUTSIDE_TAG}"])

    def test_nothing_extra_for_clean_label(self):
        self.assertEqual(self.scan(BREAD), [])

    def test_group_word_and_doubtful_terms_ignored(self):
        # "หมู่" means group; doubtful terms outside the list would only inflate Doubtful
        self.assertEqual(self.scan("ส่วนประกอบ: แป้ง\nข้อมูลโภชนาการ วิตามินบีหมู่ gelatin free"), [])

    def test_vitamin_e_amount_is_not_a_code(self):
        self.assertEqual(self.scan("ส่วนผสมหลัก: ชาด, น้ำตาล\nข้อมูลโภชนาการ วิตามิน E 260 มก. vitamin E 300 mg"), [])


if __name__ == "__main__":
    unittest.main()
