import unittest

from workflow.recommendation import format_recommendation
from workflow.recommendation_th import DISCLAIMER_TH, translate_recommendation

TEXT = format_recommendation({
    "halal_status": "Screened halal. Staff remarks: ok.\nGet JAKIM certification.", "market_opportunity": "Score 77.0, trend 62.5.",
    "business_recommendation": "Apply for certification.", "market_strategy": "Price RM7.48 - RM12.47.",
    "suitability": "Conditionally suitable"})
GOOD = "1. ผ่านการคัดกรอง JAKIM\n2. คะแนน 77.0 แนวโน้ม 62.5\n3. ขอการรับรอง\n4. ราคา RM7.48 - RM12.47"


class ThaiRecommendationTests(unittest.TestCase):
    def run_it(self, *answers):
        return translate_recommendation(TEXT, None, models=[(str(i), lambda _, a=a: a) for i, a in enumerate(answers)])

    def test_fixed_parts_come_from_code(self):
        out = self.run_it(GOOD)
        self.assertIn("5. ความเหมาะสมกับตลาดฮาลาลมาเลเซีย: เหมาะสมแบบมีเงื่อนไข", out)
        self.assertTrue(out.endswith(DISCLAIMER_TH))

    def test_changed_number_moves_on_to_the_next_model(self):
        self.assertIn("77.0", self.run_it(GOOD.replace("77.0", "71.0"), GOOD))

    def test_bad_answers_are_never_shown(self):
        for bad in (GOOD.replace("12.47", "13"), GOOD.rsplit("\n", 1)[0], GOOD.replace("ขอการรับรอง", "Apply")):
            with self.assertRaises(RuntimeError):
                self.run_it(bad)

    def test_unknown_format_is_refused(self):
        with self.assertRaises(ValueError):
            translate_recommendation("hello", None, models=[])


class FlavourTest(unittest.TestCase):
    def test_spicy_is_refused_when_the_english_does_not_say_it(self):
        from workflow.recommendation_th import thai_problem
        self.assertIn("spicy", thai_problem("a fresh, sweet option", "เผ็ดหวานอร่อย"))
        self.assertIsNone(thai_problem("a spicy snack", "ขนมรสเผ็ด"))


if __name__ == "__main__":
    unittest.main()
