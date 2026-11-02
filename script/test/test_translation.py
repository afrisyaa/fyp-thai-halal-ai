
# Import the translation function from your NLLB file
from ocr_test_NLLB import translate_text

test_phrases = [
    "น้ำตาล",
    "เกลือ",
    "นมผง",
    "แป้งสาลี",
    "น้ำมันปาล์ม"
]

for phrase in test_phrases:
    print("Thai:", phrase)
    print("English:", translate_text(phrase))
    print()
