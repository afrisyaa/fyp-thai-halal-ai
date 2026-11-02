import os
import tempfile
import unittest

import requests

from workflow.translation import Translator, codes_preserved, typhoon_translate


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


class CodeCheckTests(unittest.TestCase):
    def test_codes(self):
        self.assertTrue(codes_preserved("สาร (INS 330), E 102", "acidity regulator (INS 330), e102"))
        self.assertFalse(codes_preserved("สาร (INS 330)", "acidity regulator"))
        self.assertTrue(codes_preserved("ไม่มีรหัส", "no codes"))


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

    def test_falls_back_when_code_dropped(self):
        t = Translator(lambda s: "acidity regulator", fallback=lambda s: "acidity regulator (INS 330)")
        self.assertEqual(t("สาร (INS 330)"), "acidity regulator (INS 330)")

    def test_raises_without_fallback(self):
        def bad(s): raise RuntimeError("down")
        with self.assertRaises(RuntimeError):
            Translator(bad)("x")


if __name__ == "__main__":
    unittest.main()
