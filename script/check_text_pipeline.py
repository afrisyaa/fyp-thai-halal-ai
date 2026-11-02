"""Stage 4e: real OCR + translation + ingredient splitting. No DB, no SVM, no Ollama."""
import os
import sys

from config import get_settings          # also loads script/.env
from workflow import adapters

key = os.getenv("TYPHOON_OCR_API_KEY", "")
if not key or "put-your" in key:
    sys.exit("Set TYPHOON_OCR_API_KEY in script/.env first")
if len(sys.argv) < 2:
    sys.exit('Usage: python script\\check_text_pipeline.py "path\\to\\label.jpg"')

settings = get_settings()
image = sys.argv[1].strip('"').strip("'")
raw = adapters.make_ocr(settings)(image)
print("\n=== RAW OCR TEXT ===\n" + raw)

translated, ingredients = adapters.make_text_processor()(raw)
print("\n=== TRANSLATED ===\n" + translated)
print(f"\n=== INGREDIENT LIST ({len(ingredients)}) ===")
for item in ingredients:
    print(" -", item)