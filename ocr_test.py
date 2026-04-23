from typhoon_ocr import ocr_document
from deep_translator import GoogleTranslator
import re #ni utk nak cleankan ythe extracted text

# 1. OCR using Typhoon
text = ocr_document(
    "sample.jpg",
    model="typhoon-ocr",
    figure_language="Thai",
    task_type="v1.5",
    api_key="sk-kNWbdtO81BBUEUMvMBLq6D8M6jfD7qJLi9tYCb49Zncv8frW"
)

# step 2: clean the extracted text
def clean_text(text):
    # remove HTML tags
    text = re.sub(r"<.*?>", " ", text)

    # remove extra symbols
    text = re.sub(r"\s+", " ", text)

    return text.strip()

cleaned_text = clean_text(text)

print("RAW OCR TEXT:")
print(cleaned_text)

# STEP 42: translate text to English
translated = GoogleTranslator(
    source_lang='th',
    target_lang='en'
).translate(cleaned_text)
#source language = Thai (th) & destination = English (en)


print("\nENGLISH TRANSLATION:")
print(translated)