
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

MODEL_NAME = "Helsinki-NLP/opus-mt-th-en"

print("Loading Thai-English OPUS-MT model...")

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)

model.eval()

def translate_text(text):
    if not text or not text.strip():
        raise ValueError("Thai text is empty.")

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

    return tokenizer.decode(
        output[0],
        skip_special_tokens=True
    )


if __name__ == "__main__":
    test_phrases = [
    "น้ำตาล เกลือ นมผง แป้งสาลี น้ำมันปาล์ม",
    "ส่วนประกอบ: น้ำตาล นมผง แป้งสาลี",
    "นมผง น้ำตาล และน้ำมันปาล์ม",
    "แป้งสาลีและเกลือ"
]

    for phrase in test_phrases:
        print("Thai:", phrase)
        print("English:", translate_text(phrase))
        print()
