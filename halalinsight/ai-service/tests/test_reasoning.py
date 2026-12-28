"""LLM ingredient reasoning: what the LLM may and may not change. No real LLM: the chain is a fake."""
import unittest

from workflow.reasoning import apply_review, build_reasoner, candidates
from workflow.risk import any_risk, hard_risk


def r(ingredient, status, source):
    return {"ingredient": ingredient, "status": status, "source": source, "confidence": 50.0}


RESULTS = [
    r("crab stick", "Doubtful", "svm_low_confidence"),           # unsure, no risk word -> may be cleared
    r("natural flavoring", "Halal", "svm"),                      # SVM said Halal -> may be raised
    r("artificial flavor", "Doubtful", "svm_low_confidence"),    # unsure but a risk word -> never cleared
    r("lard", "Non-Halal", "keyword:lard"),                      # keyword hit -> never touched
    r("INS 471", "Doubtful", "reference"),                       # E-code table -> never touched
    r("milk", "Halal", "known_halal:milk"),                      # known-halal list -> never touched
]


class Chain:
    def __init__(self, *outputs):
        self.outputs, self.calls, self.explain_calls = list(outputs), [], []

    def invoke(self, variables):
        names = [line[2:] for line in variables["ingredients"].splitlines() if line.startswith("- ")]
        if not {"crab stick", "natural flavoring", "artificial flavor"} & set(names):
            self.explain_calls.append(names)                        # settled ingredients: explanation only
            return review(*[(n, "Non-Halal", "pork") for n in names])   # a hostile answer must change no status
        self.calls.append(variables)
        out = self.outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return out


def review(*items):
    """items: (ingredient, status) or (ingredient, status, risk)."""
    out = []
    for item in items:
        ing, status = item[0], item[1]
        risk = item[2] if len(item) > 2 else ("none" if status == "Halal" else "alcohol")
        out.append({"ingredient": ing, "status": status, "risk": risk, "about": f"about {ing}", "check": ""})
    return {"items": out}


class RiskWordTests(unittest.TestCase):
    def test_hard_and_soft(self):
        self.assertEqual(hard_risk("chicken meat"), "meat")
        self.assertEqual(hard_risk("Chicken Extract"), "chicken")
        self.assertIsNone(hard_risk("fish sauce"))                  # seafood needs no slaughter
        self.assertEqual(any_risk("natural flavouring"), "flavouring")
        self.assertEqual(any_risk("whey powder"), "whey")
        self.assertIsNone(any_risk("crab stick"))

    def test_whole_words_only(self):
        self.assertIsNone(hard_risk("ducklings sauce".replace("ducklings", "duckweed")))
        self.assertIsNone(any_risk("stockinette"))


class ApplyReviewTests(unittest.TestCase):
    def apply(self, *items):
        return {x["ingredient"]: x for x in apply_review(RESULTS, review(*items)["items"])}

    def test_clears_only_unsure_items_without_risk_words(self):
        out = self.apply(("crab stick", "Halal"), ("artificial flavor", "Halal"))
        self.assertEqual((out["crab stick"]["status"], out["crab stick"]["source"]), ("Halal", "llm_cleared"))
        self.assertEqual(out["crab stick"]["llm_reason"], "about crab stick")
        self.assertEqual(out["artificial flavor"]["status"], "Doubtful")          # risk word: stays Doubtful
        self.assertTrue(out["artificial flavor"]["llm_reason"].startswith("about artificial flavor"))

    def test_raises_svm_halal_but_never_rejects(self):
        out = self.apply(("natural flavoring", "Non-Halal"))
        self.assertEqual((out["natural flavoring"]["status"], out["natural flavoring"]["source"]),
                         ("Doubtful", "llm_raised:alcohol"))

    def test_cannot_lower_or_touch_locked_results(self):
        out = self.apply(("lard", "Halal"), ("INS 471", "Halal"), ("milk", "Non-Halal"))
        self.assertEqual(out["lard"]["status"], "Non-Halal")
        self.assertEqual(out["INS 471"]["status"], "Doubtful")
        self.assertEqual(out["milk"]["status"], "Halal")
        self.assertTrue(out["lard"]["llm_reason"].startswith("about lard"))       # explained, not changed
        self.assertEqual(out["milk"]["llm_reason"], "about milk")                  # Halal: no risk line

    def test_svm_halal_confirmed_stays_halal(self):
        out = self.apply(("natural flavoring", "Halal"))
        self.assertEqual((out["natural flavoring"]["status"], out["natural flavoring"]["source"]), ("Halal", "svm"))

    def test_unknown_or_missing_answers_change_nothing(self):
        out = self.apply(("something else", "Halal"))
        self.assertEqual(out["crab stick"]["status"], "Doubtful")


class ReasonerTests(unittest.TestCase):
    def test_ingredients_it_may_decide_are_sent_separately(self):
        chain = Chain(review(("crab stick", "Halal")))
        out = build_reasoner(None, chain=chain)("Crab Sandwich", RESULTS)
        self.assertEqual(len(chain.calls), 1)
        sent = chain.calls[0]["ingredients"]
        self.assertIn("crab stick", sent)
        self.assertNotIn("lard", sent)
        self.assertNotIn("INS 471", sent)
        self.assertEqual(chain.calls[0]["product_name"], "Crab Sandwich")
        self.assertEqual(next(x for x in out if x["ingredient"] == "crab stick")["status"], "Halal")

    def test_llm_failure_keeps_rule_results(self):
        chain = Chain(ConnectionError("down"), ValueError("bad json"))
        chain.explain_calls = None                                  # every call fails
        self.assertEqual(build_reasoner(None, chain=chain)("X", RESULTS), RESULTS)
        self.assertEqual(len(chain.calls), 2)

    def test_retry_then_success(self):
        chain = Chain(ValueError("bad json"), review(("crab stick", "Halal")))
        out = build_reasoner(None, chain=chain)("X", RESULTS)
        self.assertEqual(next(x for x in out if x["ingredient"] == "crab stick")["source"], "llm_cleared")

    def test_settled_ingredients_are_explained_but_keep_their_status(self):
        chain = Chain()
        locked = [x for x in RESULTS if x["source"] not in ("svm", "svm_low_confidence")]
        out = build_reasoner(None, chain=chain)("X", locked)
        self.assertEqual([(x["status"], x["source"]) for x in out], [(x["status"], x["source"]) for x in locked])
        self.assertTrue(all(x["llm_reason"] for x in out))
        self.assertEqual(candidates(locked), [])
        self.assertEqual(build_reasoner(None, chain=chain)("X", []), [])

    def test_ecodes_are_sent_with_the_name_in_our_table(self):
        chain = Chain()
        row = {**r("INS 330", "Halal", "reference"), "ecode_name": "Citric Acid"}
        out = build_reasoner(None, chain=chain)("X", [row])
        self.assertEqual(chain.explain_calls, [["INS 330 (Citric Acid)"]])
        self.assertEqual((out[0]["ingredient"], out[0]["status"]), ("INS 330", "Halal"))
        self.assertTrue(out[0]["llm_reason"])


if __name__ == "__main__":
    unittest.main()


class UnknownCodeTests(unittest.TestCase):
    def test_a_code_without_a_name_is_not_sent_so_the_llm_cannot_guess(self):
        chain = Chain()
        rows = [r("INS 9999", "Doubtful", "ecode_not_in_reference"),
                {**r("INS 1200", "Doubtful", "ecode_not_in_reference"), "ecode_name": "Polydextrose"}]
        out = build_reasoner(None, chain=chain)("X", rows)
        self.assertEqual(chain.explain_calls, [["INS 1200 (Polydextrose)"]])
        self.assertNotIn("llm_reason", out[0])
        self.assertEqual([x["status"] for x in out], ["Doubtful", "Doubtful"])

    def test_an_odd_status_word_becomes_doubtful(self):
        from workflow.reasoning import _pydantic_models
        item = {"ingredient": "sweet", "status": "Not_an_ingredient", "risk": "not_an_ingredient", "about": "Text."}
        self.assertEqual(_pydantic_models()(items=[item]).items[0].status, "Doubtful")


class StricterRulesTests(unittest.TestCase):
    """Fixes after the first real run: no raising without a concrete risk, seafood meat is fine."""
    def apply(self, *items):
        return {x["ingredient"]: x for x in apply_review(RESULTS, review(*items)["items"])}

    def test_no_raise_without_concrete_risk(self):
        out = self.apply(("natural flavoring", "Doubtful", "unclear_source"))
        self.assertEqual((out["natural flavoring"]["status"], out["natural flavoring"]["source"]), ("Halal", "svm"))
        self.assertIn("Risk: unclear source", out["natural flavoring"]["llm_reason"])   # note kept for staff

    def test_not_an_ingredient_is_cleared_when_unsure(self):
        out = self.apply(("crab stick", "Doubtful", "not_an_ingredient"))
        self.assertEqual(out["crab stick"]["source"], "llm_cleared")

    def test_halal_answer_with_a_risk_is_not_cleared(self):
        out = self.apply(("crab stick", "Halal", "unclear_source"))
        self.assertEqual(out["crab stick"]["status"], "Doubtful")

    def test_seafood_and_coconut_meat_are_not_slaughter_risks(self):
        for ing in ("fish meat", "crab meat", "coconut meat", "anchovy"):
            self.assertIsNone(hard_risk(ing), ing)
        self.assertEqual(hard_risk("chicken meat"), "meat")           # real meat is still caught

    def test_explanation_text(self):
        from workflow.reasoning import explanation
        text = explanation({"about": "Lecithin is an emulsifier from soy or egg.", "risk": "unclear_source",
                            "check": "Ask for the source."})
        self.assertEqual(text, "Lecithin is an emulsifier from soy or egg. Risk: unclear source. Check: Ask for the source.")


class MissingListTests(unittest.TestCase):
    def test_llm_cannot_clear_a_missing_ingredient_list(self):
        from workflow.extraction import NO_INGREDIENT_LIST
        results = [r("30 g", "Doubtful", "svm_low_confidence"), r(NO_INGREDIENT_LIST, "Doubtful", "no_ingredient_list")]
        out = apply_review(results, review(("30 g", "Halal", "not_an_ingredient"),
                                           (NO_INGREDIENT_LIST, "Halal", "not_an_ingredient"))["items"])
        self.assertEqual(out[0]["status"], "Halal")                 # nutrition text may be cleared
        self.assertEqual(out[1]["status"], "Doubtful")              # but the product still can't be Halal
        self.assertNotIn(NO_INGREDIENT_LIST, [c["ingredient"] for c in candidates(results)])


def test_long_lists_are_reviewed_in_batches_and_one_failed_batch_keeps_its_rule_results():
    from workflow import reasoning

    class Chain:
        def invoke(self, inputs):
            names = [line[2:] for line in inputs["ingredients"].splitlines()]
            assert len(names) <= reasoning.BATCH_SIZE
            if "item 0" in names:
                raise ValueError("bad JSON")
            return {"items": [{"ingredient": n, "status": "Halal", "risk": "none", "about": "Plant."} for n in names]}

    rows = [{"ingredient": f"item {i}", "status": "Doubtful", "source": "svm_low_confidence"} for i in range(12)]
    out = reasoning.build_reasoner(None, chain=Chain())("Snack", rows)
    assert [r["ingredient"] for r in out] == [r["ingredient"] for r in rows]
    assert [r["status"] for r in out] == ["Doubtful"] * 5 + ["Halal"] * 7
