"""Stage 4e-2: Typhoon translation + ingredient splitting on a saved OCR result. No OCR, DB or SVM."""
import os
import sys
import time

from config import get_settings
from ocr_test import clean_text
from workflow import adapters
from workflow.translation import codes_preserved, typhoon_translate

RAW = """ส่วนประกอบที่สำคัญ : คอมบูชะ (ผลิตจากน้ำชาอู่หลง)
93.69%, น้ำตาล 5%, ฟรุกโตส 1%, สารควบคุมความเป็นกรด (INS 330), วัตถุที่ให้ความหวานแทนน้ำตาล (ซูคราโลส), ผลิตโดยใช้จุลินทรีย์แล็กโทบาซิลลัส พาราคาเซอี

73-1-08050-6-0001/

ข้อมูลสำหรับผู้แพ้อาหาร : อาจมีผลิตภัณฑ์ของนม"""

settings = get_settings()
key = os.getenv("TYPHOON_OCR_API_KEY", "")
if not key or "put-your" in key:
    sys.exit("Set TYPHOON_OCR_API_KEY in script/.env first")

cleaned = clean_text(RAW)
t0 = time.perf_counter()
english = typhoon_translate(cleaned, api_key=key, base_url=settings.typhoon_base_url,
                            model=settings.typhoon_text_model, timeout=settings.translation_timeout)
print(f"[{time.perf_counter() - t0:.1f}s] model = {settings.typhoon_text_model}")
print("\n=== TRANSLATED (Typhoon) ===\n" + english)
print("\nINS/E codes kept:", codes_preserved(cleaned, english))

translated, ingredients = adapters.make_text_processor(settings)(RAW)
print(f"\n=== INGREDIENT LIST ({len(ingredients)}) ===")
for item in ingredients:
    print(" -", item)