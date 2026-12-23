import unittest
from types import SimpleNamespace
from tests.fakes import MARKET
from workflow.recommendation import (build_recommender, fallback_recommendation, format_recommendation,
                                     halal_basis, invented_numbers, prompt_variables)

MARKET_PLUS = {**MARKET, "suggested_price_min": 4.88, "suggested_price_max": 8.13, "top_preferences": ["crunchy", "tasty"]}
STATE = {"product_name": "Chips", "category": "Snacks", "assessed_status": "Halal", "market": dict(MARKET_PLUS)}
SETTINGS = SimpleNamespace(ollama_model="phi3")
GOOD = {"halal_status": "Screened halal; get JAKIM certification before halal claims.",
        "market_opportunity": "Sentiment of 70.0 is a strength, trend interest of 55.0 is moderate.",
        "business_recommendation": "List on Shopee first.",
        "market_strategy": "Price between RM4.88 and RM8.13 and stress the crunchy taste."}


class Chain:
    """Fake LangChain chain: returns the queued outputs in order and records the prompt variables."""
    def __init__(self, *outputs):
        self.outputs, self.seen = list(outputs), []

    def invoke(self, variables):
        self.seen.append(variables)
        out = self.outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return out


class RecommendationTests(unittest.TestCase):
    def run_rec(self, *outputs, state=STATE):
        chain = Chain(*outputs)
        return build_recommender(SETTINGS, chain=chain)(state), chain

    def test_llm_success_uses_given_facts(self):
        out, chain = self.run_rec(dict(GOOD))
        self.assertEqual(out["source"], "llm")
        self.assertIn("not an official halal certification", out["text"])
        v = chain.seen[0]
        self.assertEqual((v["category"], v["marketability_score"]), ("Snacks", 58.0))
        self.assertIn("RM4.88 - RM8.13", v["price_line"])
        self.assertIn("crunchy, tasty", v["preference_line"])

    def test_suitability_decided_by_code_not_llm(self):
        out, _ = self.run_rec({**GOOD, "suitability": "Not recommended"})       # LLM tries to re-rate
        self.assertIn("Suitability for Malaysian halal market: Conditionally suitable", out["text"])

    def test_invented_number_is_retried_then_falls_back(self):
        # the real phi3 answer said "Product risk assessment: >50%"
        bad = {**GOOD, "halal_status": "Product risk is >50%."}
        out, chain = self.run_rec(bad, dict(GOOD))
        self.assertEqual((out["source"], len(chain.seen)), ("llm", 2))
        out, _ = self.run_rec(bad, bad)
        self.assertEqual(out["source"], "fallback")

    def test_llm_failure_uses_labelled_fallback(self):
        out, _ = self.run_rec(ConnectionError("ollama down"), ConnectionError("ollama down"))
        self.assertEqual(out["source"], "fallback")
        self.assertIn("58.0", out["text"])

    def test_invalid_llm_output_uses_fallback(self):
        out, _ = self.run_rec({**GOOD, "halal_status": ""}, {**GOOD, "halal_status": ""})
        self.assertEqual(out["source"], "fallback")

    def test_groq_first_then_ollama_backup_then_template(self):
        # Groq answers -> Ollama is never called
        groq, ollama = Chain(dict(GOOD)), Chain(dict(GOOD))
        out = build_recommender(SETTINGS, chains=[("groq:gpt-oss", groq), ("phi3", ollama)])(STATE)
        self.assertEqual((out["source"], out["model"], len(ollama.seen)), ("llm", "groq:gpt-oss", 0))

        # Groq down -> no second try on Groq, straight to Ollama
        groq, ollama = Chain(ConnectionError("no internet")), Chain(dict(GOOD))
        out = build_recommender(SETTINGS, chains=[("groq:gpt-oss", groq), ("phi3", ollama)])(STATE)
        self.assertEqual((out["model"], len(groq.seen)), ("phi3", 1))

        # Groq invents numbers twice, Ollama is down -> template
        bad = {**GOOD, "market_strategy": "Price at RM13."}
        groq, ollama = Chain(bad, bad), Chain(ConnectionError("ollama down"))
        out = build_recommender(SETTINGS, chains=[("groq:gpt-oss", groq), ("phi3", ollama)])(STATE)
        self.assertEqual((out["source"], len(groq.seen)), ("fallback", 2))

    def test_competition_meaning_is_spelled_out(self):
        v = prompt_variables(STATE)
        from workflow.recommendation import HUMAN_PROMPT
        self.assertIn("crowded", HUMAN_PROMPT.format(**v).lower())

    def test_staff_approval_and_remarks_reach_the_prompt(self):
        state = {**STATE, "assessed_status": "Doubtful",
                 "verification": {"decision": "Approved", "remarks": "INS 471 is plant based"}}
        basis = halal_basis(state)
        self.assertIn("APPROVED", basis)
        self.assertIn("INS 471 is plant based", basis)
        # numbers from the remarks are facts too, so the LLM may repeat "471"
        out, _ = self.run_rec({**GOOD, "halal_status": "Staff confirmed INS 471 is plant based."}, state=state)
        self.assertEqual(out["source"], "llm")

    def test_works_without_optional_market_extras(self):
        v = prompt_variables({**STATE, "market": dict(MARKET)})
        self.assertEqual((v["price_line"], v["preference_line"]), ("", ""))

    def test_invented_numbers(self):
        facts = ["Marketability score: 77.8 (High), price RM6.23"]
        self.assertEqual(invented_numbers(["Score 77.8 and RM6.23"], facts), [])
        self.assertEqual(invented_numbers(["Score 77.75"], facts), [])           # rounding is fine
        self.assertEqual(invented_numbers(["Risk >50%", "costs RM9"], facts), ["50", "9"])

    def test_fallback_suitability_and_numbers(self):
        v = prompt_variables(STATE)
        rec = fallback_recommendation(v)
        self.assertEqual(rec["suitability"], "Conditionally suitable")
        self.assertIn("RM6.50", format_recommendation(rec))


if __name__ == "__main__":
    unittest.main()
