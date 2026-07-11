from typhoon_ocr import ocr_document

result = ocr_document(
    "sample.jpg",
    model="typhoon-ocr",
    figure_language="Thai",
    task_type="v1.5"
)

print(result)