import os
import tempfile
import unittest

import requests

from workflow.cache import text_sha256
from workflow.translation import Translator, codes_preserved, missing_codes, typhoon_translate


class FakeResp:
    def __init__(self, status=200, content="ok"):
        self.status_code, self._content = status, content

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")

    def json(self):
        return {"choices": [{"message": {"content": self._content}}]}


def poster(*responses):
    seq = list(responses)
    calls = []

    def post(url, **kw):
        calls.append(kw)
        item = seq.pop(0)
        if isinstance(item, Exception):
            raise item
        return item
    post.calls = calls
    return post


KW = dict(api_key="k", base_url="http://x/v1", model="m", sleep=lambda s: None)


class TyphoonCallTests(unittest.TestCase):
    def test_success_and_request_shape(self):
        post = poster(FakeResp(content="  sugar  "))
        self.assertEqual(typhoon_translate("น้ำตาล", post=post, **KW), "sugar")
        body = post.calls[0]["json"]
        self.assertEqual(body["temperature"], 0)
        self.assertEqual(body["messages"][1]["content"], "น้ำตาล")
        self.assertEqual(post.calls[0]["headers"]["Authorization"], "Bearer k")

    def test_retries_429_then_succeeds(self):
        post = poster(FakeResp(429), FakeResp(503), FakeResp(content="ok"))
        self.assertEqual(typhoon_translate("x", post=post, **KW), "ok")
        self.assertEqual(len(post.calls), 3)

    def test_gives_up_after_max_attempts(self):
        post = poster(FakeResp(429), FakeResp(429), FakeResp(429))
        with self.assertRaises(RuntimeError):
            typhoon_translate("x", post=post, **KW)

    def test_auth_error_not_retried(self):
        post = poster(FakeResp(401))
        with self.assertRaises(requests.HTTPError):
            typhoon_translate("x", post=post, **KW)
        self.assertEqual(len(post.calls), 1)

    def test_network_error_retried(self):
        post = poster(requests.ConnectionError("down"), FakeResp(content="ok"))
        self.assertEqual(typhoon_translate("x", post=post, **KW), "ok")

    def test_empty_translation_rejected(self):
        with self.assertRaises(ValueError):
            typhoon_translate("x", post=poster(FakeResp(content="   ")), **KW)

    def test_hint_added_to_system_prompt(self):
        post = poster(FakeResp(content="ok"))
        typhoon_translate("x", post=post, hint="Keep INS 451.", **KW)
        self.assertTrue(post.calls[0]["json"]["messages"][0]["content"].endswith("Keep INS 451."))


class CodeCheckTests(unittest.TestCase):
    def test_codes(self):
        self.assertTrue(codes_preserved("สาร (INS 330), E 102", "acidity regulator (INS 330), e102"))
        self.assertFalse(codes_preserved("สาร (INS 330)", "acidity regulator"))
        self.assertTrue(codes_preserved("ไม่มีรหัส", "no codes"))

    def test_words_ending_in_e_are_not_codes(self):
        # image 8850329145027 was rejected because "Date 2025" looked like code E2025
        self.assertTrue(codes_preserved("Date 2025 best before 2026", "expiry 2025"))
        self.assertTrue(codes_preserved("proteins 300 g", "protein 300 g"))
        self.assertTrue(codes_preserved("E 20251", "lot number"))

    def test_code_right_after_thai_letter(self):
        self.assertEqual(missing_codes("สารควบคุมความเป็นกรดINS330", "acidity regulator"), ["330"])


def primary_returning(*outputs):
    """Fake primary translator that records the hint it was given each time."""
    seq, hints = list(outputs), []

    def primary(text, hint=None):
        hints.append(hint)
        return seq.pop(0)
    primary.hints = hints
    return primary


class TranslatorTests(unittest.TestCase):
    def test_cache_prevents_second_call(self):
        calls = []
        with tempfile.TemporaryDirectory() as d:
            t = Translator(lambda s: calls.append(s) or "sugar", cache_path=os.path.join(d, "c", "t.json"))
            self.assertEqual(t("น้ำตาล"), "sugar")
            self.assertEqual(t("น้ำตาล"), "sugar")
        self.assertEqual(len(calls), 1)

    def test_falls_back_when_primary_fails(self):
        def bad(s): raise RuntimeError("typhoon down")
        t = Translator(bad, fallback=lambda s: "from google")
        self.assertEqual(t("x"), "from google")

    def test_retries_with_hint_when_code_dropped(self):
        primary = primary_returning("acidity regulator", "acidity regulator (INS 330)")
        t = Translator(primary, fallback=lambda s: self.fail("fallback should not be needed"))
        self.assertEqual(t("สาร (INS 330)"), "acidity regulator (INS 330)")
        self.assertIsNone(primary.hints[0])
        self.assertIn("330", primary.hints[1])

    def test_invented_codes_retried_then_removed(self):
        # real case, label 8850096848510: the Thai text has no preservatives at all
        src = "น้ำนมอัลมอนด์ 99.3%, วัตถุเจือปนอาหาร (INS 332), แต่งกลิ่นเลียนธรรมชาติ"
        bad = "almond milk 99.3%, food additive (INS 332), natural flavoring, preservatives (E202, E211, E218)."
        primary = primary_returning(bad, bad)
        out = Translator(primary, fallback=lambda s: self.fail("fallback should not be needed"))(src)
        self.assertEqual(out, "almond milk 99.3%, food additive (INS 332), natural flavoring, preservatives.")
        self.assertIn("NOT in the source", primary.hints[1])
        self.assertIn("202", primary.hints[1])

    def test_bad_cached_translation_is_not_reused(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "t.json")
            Translator(lambda s, hint=None: "salt (E218)", cache_path=path).cache.set(text_sha256("เกลือ"), "salt (E218)")
            out = Translator(lambda s, hint=None: "salt", cache_path=path)("เกลือ")
        self.assertEqual(out, "salt")

    def test_falls_back_when_code_still_dropped_after_hint(self):
        primary = primary_returning("acidity regulator", "acidity regulator again")
        t = Translator(primary, fallback=lambda s: "acidity regulator (INS 330)")
        self.assertEqual(t("สาร (INS 330)"), "acidity regulator (INS 330)")
        self.assertEqual(len(primary.hints), 2)

    def test_raises_without_fallback(self):
        def bad(s): raise RuntimeError("down")
        with self.assertRaises(RuntimeError):
            Translator(bad)("x")


if __name__ == "__main__":
    unittest.main()
