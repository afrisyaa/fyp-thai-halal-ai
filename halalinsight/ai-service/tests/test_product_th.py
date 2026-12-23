import unittest

from workflow.product_th import english_name, translate_names, translate_product


def model(*answers):
    left = list(answers)
    return ("fake", lambda text, prompt: left.pop(0))


class ThaiProductTests(unittest.TestCase):
    def test_codes_are_not_sent_and_a_bad_line_stays_english(self):
        sent = []

        def fake(text, prompt):
            sent.append(text)
            return "1. มะขาม\n2. เกลือ 9\n3. ขิง"
        out = translate_product(["tamarind", "INS 330", "INS 150a", "salt 5", "Sugar", "ginger"], "", None, [("f", fake)])
        self.assertEqual(sent, ["1. tamarind\n2. salt 5\n3. ginger"])
        self.assertEqual(out, {"ingredients": {"Sugar": "น้ำตาล", "tamarind": "มะขาม", "ginger": "ขิง"}, "note": None})

    def test_missing_line_is_refused_so_names_cannot_shift(self):
        self.assertEqual(translate_product(["tamarind", "ginger"], "", None, [model("1. ขิง")])["ingredients"], {})

    def test_note_that_loses_the_not_is_refused(self):
        note = "INS 307b is a non-halal ingredient."
        self.assertIsNone(translate_product([], note, None, [model("1. INS 307b เป็นฮาลาล")])["note"])
        good = "INS 307b เป็นส่วนผสมที่ไม่ฮาลาล"
        self.assertEqual(translate_product([], note, None, [model("1. INS 307b เป็นฮาลาล"), model("1. " + good)])["note"], good)

    def test_only_thai_product_names_are_translated(self):
        out = translate_names(["น้ำพริกเผา", "JD1", "ชา 3in1"], None, [model("1. Roasted chilli paste\n2. Tea")])
        self.assertEqual(out, {"น้ำพริกเผา": "Roasted chilli paste"})

    def test_name_that_loses_pork_or_swaps_seaweed_is_refused(self):
        out = translate_names(["ไส้กรอกหมู", "สาหร่ายทอดกรอบ", "ขนมหมู่บ้าน"], None,
                              [model("1. Sausage\n2. Crispy squid\n3. Village snack")])
        self.assertEqual(out, {"ขนมหมู่บ้าน": "Village snack"})

    def test_english_name_falls_back_to_the_original(self):
        self.assertEqual(english_name("ชาไทย", None, [model("1. Thai tea")]), "Thai tea")
        self.assertEqual(english_name("ชาไทย", None, [model("sorry")]), "ชาไทย")
        self.assertEqual(english_name("Thai tea", None, []), "Thai tea")

    def test_note_with_broken_letters_or_a_false_certified_is_refused(self):
        good = "ผงชูรสนี้ได้รับการอนุมัติว่าฮาลาล"
        out = translate_product([], "This MSG is halal approved.", None, [
            model("1. มอนوسodium นี้ฮาลาล"), model("1. ผงชูรสนี้ได้รับการรับรองฮาลาล"), model("1. " + good)])
        self.assertEqual(out["note"], good)


if __name__ == "__main__":
    unittest.main()
