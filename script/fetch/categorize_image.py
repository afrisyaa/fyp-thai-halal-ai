import os
import shutil

# import function halal pipeline kau
from halal_svm import (
    extract_text,
    clean_text,
    translate_text,
    check_halal
)

# ====================================
# FOLDER PATH
# ====================================

SOURCE_FOLDER = r"C:\Users\USER\OneDrive\Desktop\fyp thai halal ai\thai_ingredient_dataset"

HALAL_FOLDER = os.path.join(SOURCE_FOLDER, "HALAL")
DOUBTFUL_FOLDER = os.path.join(SOURCE_FOLDER, "DOUBTFUL")
HARAM_FOLDER = os.path.join(SOURCE_FOLDER, "HARAM")

# create folders
os.makedirs(HALAL_FOLDER, exist_ok=True)
os.makedirs(DOUBTFUL_FOLDER, exist_ok=True)
os.makedirs(HARAM_FOLDER, exist_ok=True)

# supported image types
IMAGE_EXTENSIONS = (
    ".jpg",
    ".jpeg",
    ".png",
    ".webp"
)

print("\n===================================")
print("THAI PRODUCT IMAGE CATEGORIZER")
print("===================================\n")

# ====================================
# LOOP ALL IMAGES
# ====================================

for filename in os.listdir(SOURCE_FOLDER):

    if not filename.lower().endswith(IMAGE_EXTENSIONS):
        continue

    image_path = os.path.join(
        SOURCE_FOLDER,
        filename
    )

    print("\n-----------------------------------")
    print("Processing:", filename)
    print("-----------------------------------")

    try:

        # OCR
        raw_text = extract_text(image_path)

        # Clean
        cleaned = clean_text(raw_text)

        # Translate
        translated = translate_text(cleaned)

        # Halal Classification
        result = check_halal(translated)

        print("\nFINAL RESULT:", result)

        # ====================================
        # MOVE FILE TO CATEGORY FOLDER
        # ====================================

        if result == "HALAL":

            destination = os.path.join(
                HALAL_FOLDER,
                filename
            )

        elif result == "DOUBTFUL":

            destination = os.path.join(
                DOUBTFUL_FOLDER,
                filename
            )

        else:

            destination = os.path.join(
                HARAM_FOLDER,
                filename
            )

        shutil.copy2(
            image_path,
            destination
        )

        print("Saved to:", destination)

    except Exception as e:

        print("ERROR:", filename)
        print(e)

print("\n===================================")
print("DONE")
print("===================================")