import unittest
from types import SimpleNamespace
from tests.fakes import MARKET
from workflow.recommendation import build_recommender, fallback_recommendation, format_recommendation

STATE = {"product_name": "Chips", "category": "Snacks", "assessed_status": "Halal", "market": dict(MARKET)}
SETTINGS = SimpleNamespace(ollama_model="phi3")


class OkChain:
    def invoke(self, variables):
        assert variables["category"] == "Snacks" and variables["marketability_score"] == 58.0
        return {"risk_assessment": "r", "market_opportunity": "m", "business_recommendation": "b",
                "market_strategy": "s", "suitability": "Conditionally suitable"}


class BadChain:
    def invoke(self, variables): raise ConnectionError("ollama down")


class EmptyFieldChain:
    def invoke(self, variables):
        return {"risk_assessment": "", "market_opportunity": "m", "business_recommendation": "b",
                "market_strategy": "s", "suitability": "Suitable"}


class RecommendationTests(unittest.TestCase):
    def test_llm_success(self):
        out = build_recommender(SETTINGS, chain=OkChain())(STATE)
        self.assertEqual(out["source"], "llm")
        self.assertIn("not an official halal certification", out["text"])

    def test_llm_failure_uses_labelled_fallback(self):
        out = build_recommender(SETTINGS, chain=BadChain())(STATE)
        self.assertEqual(out["source"], "fallback")
        self.assertIn("58.0", out["text"])

    def test_invalid_llm_output_uses_fallback(self):
        self.assertEqual(build_recommender(SETTINGS, chain=EmptyFieldChain())(STATE)["source"], "fallback")

    def test_fallback_suitability_follows_score_band(self):
        mk = lambda s: {"halal_basis": "x", "category": "c", "market": {**MARKET, "marketability_status": s}}
        self.assertEqual(fallback_recommendation(mk("High potential in Malaysian market"))["suitability"], "Suitable")
        self.assertEqual(fallback_recommendation(mk("Low potential in Malaysian market"))["suitability"], "Not recommended")

    def test_fallback_uses_only_supplied_numbers(self):
        text = format_recommendation(fallback_recommendation(
            {"halal_basis": "x", "category": "Snacks", "market": MARKET}))
        self.assertIn("RM6.50", text)


if __name__ == "__main__":
    unittest.main()
