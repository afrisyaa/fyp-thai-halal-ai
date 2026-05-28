from ocr_test import *
from ocr_halal import check_halal
from ocr_halal import staff_verification
from category_classifier import detect_category
from market_analysis1 import analyze_market

image_path = r"C:\Users\USER\OneDrive\Desktop\fyp thai halal ai\thai_ingredient_dataset\8850987101489.jpg"
raw_text = extract_text(image_path)

cleaned_text = clean_text(raw_text)

translated_text = translate_text(cleaned_text)

processed_text = preprocess_ingredients(translated_text)
print("\nCLEAN INGREDIENT TEXT:")
print(processed_text)

halal_status = check_halal(processed_text)

if halal_status == "HALAL":

    print("\nProduct approved.")
    category = detect_category(processed_text)

    print("Proceeding to Market Analysis...")
    analyze_market(
    processed_text)


elif halal_status == "DOUBTFUL":

    print("\nHuman intervention required.")
    print("Product contains doubtful ingredients.")

    user_choice = input(
        "\nType 'yes' to Get Verified: ").lower()

    if user_choice == "yes":

        verified_result = staff_verification()

        if verified_result == "HALAL":

            print("\nProduct approved.")
            category = detect_category(processed_text)

            print("Proceeding to Market Analysis...")
            analyze_market(
            processed_text)


        else:

            print("\nProduct rejected.")
else:

        print("\nProduct rejected.")
        print("Non-halal ingredients detected.")
        print("Please modify ingredients.")

