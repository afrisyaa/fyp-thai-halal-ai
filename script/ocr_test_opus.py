from typhoon_ocr import ocr_document
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import re

# =========================
# 1. OCR FUNCTION
# =========================

def extract_text(image_path):

    text = ocr_document(
        image_path,
        model="typhoon-ocr",
        figure_language="Thai",
        task_type="v1.5",
        api_key="sk-kNWbdtO81BBUEUMvMBLq6D8M6jfD7qJLi9tYCb49Zncv8frW"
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


MODEL_NAME = "Helsinki-NLP/opus-mt-th-en"

print("Loading Thai-English OPUS-MT model...")

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
model.eval()

def translate_text(text):
    if not text or not text.strip():
        raise ValueError("OCR text is empty.")

    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        max_length=512
    )

    with torch.no_grad():
        output = model.generate(
            **inputs,
            max_new_tokens=128
        )

    translated = tokenizer.decode(
        output[0],
        skip_special_tokens=True
    )

    return translated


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
        "image"
    ]

    for word in remove_words:
        text = text.replace(word, "")

    # remove percentages
    text = re.sub(r"\d+\.\d+%", "", text)

    # remove brackets
    text = re.sub(r"\(.*?\)", "", text)

    # clean INS codes
    text = re.sub(r"ins\s*(\d+)", r"INS \1", text)

    #replace "/" with ","
    text = text.replace("/", ",")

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

    image_path = r"C:\Users\USER\OneDrive\Desktop\fyp thai halal ai\thai_ingredient_dataset\8850987101489.jpg"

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