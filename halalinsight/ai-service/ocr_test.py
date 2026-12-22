from typhoon_ocr import ocr_document
from deep_translator import GoogleTranslator
import os
import re
import time

# =========================
# 1. OCR FUNCTION
# =========================

def extract_text(image_path):

    text = ocr_document(
        image_path,
        model="typhoon-ocr",
        figure_language="Thai",
        task_type="v1.5",
        api_key=os.environ["TYPHOON_OCR_API_KEY"]
    )

    return text

# =========================
# 2. CLEAN OCR TEXT
# =========================

def clean_text(text):

    # remove HTML tags
    text = re.sub(r"<.*?>", " ", text)

    # remove extra spaces
    text = re.sub(r"\s+", " ", text)

    cleaned = text.strip()

    return cleaned

# =========================
# 3. TRANSLATE FUNCTION
# =========================

def translate_text(text, max_attempts=4):
    # The free Google endpoint rate-limits; retry with growing waits instead of crashing.
    from deep_translator.exceptions import TooManyRequests

    translator = GoogleTranslator(source='th', target='en')

    for attempt in range(1, max_attempts + 1):
        try:
            return translator.translate(text)
        except TooManyRequests:
            if attempt == max_attempts:
                raise
            wait = 5 * attempt  # 5s, 10s, 15s
            print(f"Translator rate-limited; retrying in {wait}s "
                  f"(attempt {attempt}/{max_attempts})", flush=True)
            time.sleep(wait)

# =========================
# 4. PREPROCESS INGREDIENTS
# =========================

def preprocess_ingredients(text):

    # lowercase
    text = text.lower()

     # remove company/manufacturer info
    remove_words = [
        "approximately important components",
        "important ingredients",
        "ingredients",
        "allergy information",
        "contains",
        "natural imitation flavor added",
        "acidity regulator",
        "thickener",
        "food flavor enhancers",
        "produced by",
        "company limited",
        "produced by",
        "company limited",
        "information for food allergies",
        "contains dairy products",
        "brand",
        "may contain",
        "and may contain",
        "and",
        "old strains from Bulgaria",
        "important ingredients",
        "important components",
        "approximately",
        "image",
        # label words / descriptors seen on real labels (Typhoon translation wording)
        "key ingredients",
        "key components",
        "main ingredients",
        "main components",
        "allergen information",
        "produced using",
        "produced from",
        "made from",
        "made with",
        "derived from",
        "microorganisms",
        "microorganism",
        "sugar substitute",
        "sweeteners",
        "sweetener"
    ]

    # longest phrase first, so "key ingredients" is removed before the shorter "ingredients"
    for word in sorted(set(w.lower() for w in remove_words), key=len, reverse=True):
        # whole-word match only: plain str.replace("and", "") used to damage words like "sandwich"
        text = re.sub(rf"\b{re.escape(word)}\b", "", text)

    # remove percentages (85%, 1.6%)
    text = re.sub(r"\d+(\.\d+)?\s*%", "", text)

    # remove brackets, but keep INS / E-codes written inside them (needed for the E-code check)
    text = re.sub(r"\(\s*((?:ins|e)\s*\d{3,4}[a-z]?)\s*\)", r", \1, ", text)
    # other bracket contents are real ingredients too ("sweetener (sucralose)"), so keep them as items
    text = text.replace("(", ",").replace(")", ",")

    # clean INS codes
    text = re.sub(r"ins\s*(\d+)", r"INS \1", text)

    # remove registration numbers such as 73-1-08050-6-0001
    text = re.sub(r"\b\d+(?:-\d+){2,}\b", " ", text)

    #replace "/" ":" ";" with ","
    text = text.replace("/", ",").replace(":", ",").replace(";", ",")

    # remove weird symbols
    text = re.sub(r"[^a-zA-Z0-9,\s]", " ", text)

    # remove extra spaces
    text = re.sub(r"\s+", " ", text)

    # split by comma
    ingredients = text.split(",")
    

    clean_ingredients = []

    for item in ingredients:

        item = item.strip()

        # remove short useless text
        if len(item) < 3:
            continue

        clean_ingredients.append(item)

    # remove duplicates
    clean_ingredients = list(dict.fromkeys(clean_ingredients))

    # combine back into one string
    final_text = ", ".join(clean_ingredients)

    return final_text


# =========================
# TESTING
# =========================

if __name__ == "__main__":

    import sys
    image_path = sys.argv[1]

    # OCR
    raw_text = extract_text(image_path)

    print("\nRAW OCR TEXT:\n")
    print(raw_text)

    # clean OCR text
    cleaned_text = clean_text(raw_text)

    # translate
    translated_text = translate_text(cleaned_text)

    print("\nENGLISH TRANSLATION:\n")
    print(translated_text)

    # preprocess ingredients
    processed_text = preprocess_ingredients(translated_text)

    print("\nCLEAN INGREDIENT TEXT:\n")
    print(processed_text)