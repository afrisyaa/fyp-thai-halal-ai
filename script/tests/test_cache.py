import os
import tempfile
import unittest
from types import SimpleNamespace

from workflow.adapters import make_ocr
from workflow.cache import JsonCache


class JsonCacheTests(unittest.TestCase):
    def test_roundtrip_and_missing_file(self):
        with tempfile.TemporaryDirectory() as d:
            c = JsonCache(os.path.join(d, "sub", "c.json"))
            self.assertIsNone(c.get("k"))
            c.set("k", "ข้อความ")
            self.assertEqual(JsonCache(c.path).get("k"), "ข้อความ")

    def test_broken_file_is_treated_as_empty(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "c.json")
            with open(path, "w") as f:
                f.write("{not json")
            self.assertIsNone(JsonCache(path).get("k"))

    def test_disabled_without_path(self):
        c = JsonCache(None)
        c.set("k", "v")
        self.assertIsNone(c.get("k"))


class OcrCacheTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.settings = SimpleNamespace(ocr_cache_path=os.path.join(self.dir.name, "ocr.json"),
                                        allowed_image_extensions=(".jpg",), max_image_bytes=1000)
        self.calls = []

    def tearDown(self):
        self.dir.cleanup()

    def image(self, name, data=b"label-bytes"):
        path = os.path.join(self.dir.name, name)
        with open(path, "wb") as f:
            f.write(data)
        return path

    def ocr(self, text="ส่วนประกอบ น้ำตาล"):
        return make_ocr(self.settings, extract_text=lambda p: self.calls.append(p) or text)

    def test_same_image_is_read_once_even_if_renamed(self):
        ocr = self.ocr()
        self.assertEqual(ocr(self.image("a.jpg")), "ส่วนประกอบ น้ำตาล")
        self.assertEqual(self.ocr()(self.image("copy.jpg")), "ส่วนประกอบ น้ำตาล")   # new process, same bytes
        self.assertEqual(len(self.calls), 1)

    def test_different_image_is_not_a_hit(self):
        ocr = self.ocr()
        ocr(self.image("a.jpg"))
        ocr(self.image("b.jpg", b"other"))
        self.assertEqual(len(self.calls), 2)

    def test_empty_result_not_cached(self):
        ocr = self.ocr(text="  ")
        path = self.image("a.jpg")
        ocr(path)
        ocr(path)
        self.assertEqual(len(self.calls), 2)


if __name__ == "__main__":
    unittest.main()
