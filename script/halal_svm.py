import pandas as pd
import re

# OCR
from typhoon_ocr import ocr_document
from deep_translator import GoogleTranslator

# Machine learning tools
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report
from sklearn.metrics import accuracy_score


# =========================
# 1. LOAD HALAL DATASET
# =========================

data = pd.read_csv(
    r"C:\Users\USER\OneDrive\Desktop\fyp thai halal ai\dataset\halal_dataset.csv"
)

print("\n-Halal Dataset Loaded-")


# =========================
# 2. PREPARE TRAINING DATA
# =========================

X = data["text"]
y = data["label"]


# =========================
# 3. SPLIT TRAIN AND TEST DATA
# =========================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)


# =========================
# 4. BUILD SVM MODEL
# =========================

model = Pipeline([
    ("tfidf", TfidfVectorizer()),
    ("classifier", LinearSVC())
])


# =========================
# 5. TRAIN MODEL
# =========================

model.fit(X_train, y_train)

print("\n-SVM Halal Model Trained-")


# =========================
# 6. TEST MODEL
# =========================

predictions = model.predict(X_test)

accuracy = accuracy_score(
    y_test,
    predictions
)

print(f"\nHalal SVM Model Accuracy: {accuracy*100:.2f}%")

print("\nHalal SVM Classification Report:")
print(
    classification_report(
        y_test,
        predictions
    )
)


# =========================
# 7. LOAD E-CODE DATASET
# =========================

ecodes = pd.read_csv(
    r"C:\Users\USER\OneDrive\Desktop\fyp thai halal ai\dataset\ecodes.csv"
)

ecode_dict = dict(
    zip(
        ecodes["ecode"],
        ecodes["status"]
    )
)

print("\n-E-Code system ready-")


# =========================
# 8. OCR FUNCTION
# =========================

def extract_text(image_path):

    print("\nStep 1: OCR Extraction")

    text = ocr_document(
        image_path,
        model="typhoon-ocr",
        figure_language="Thai",
        task_type="v1.5",
        api_key="sk-kNWbdtO81BBUEUMvMBLq6D8M6jfD7qJLi9tYCb49Zncv8frW"
    )

    print("\nRaw OCR Text:\n")
    print(text)

    return text


# =========================
# 9. TEXT CLEANING FUNCTION
# =========================

def clean_text(text):

    print("\nStep 2: Cleaning Extracted Text")

    text = re.sub(r"<.*?>", " ", text)
    text = re.sub(r"\s+", " ", text)

    cleaned = text.strip()

    print("\nCleaned Text:\n")
    print(cleaned)

    return cleaned


# =========================
# 10. TRANSLATION FUNCTION
# =========================

def translate_text(text):

    print("\nStep 3: Translating to English")

    translated = GoogleTranslator(
        source_lang="th",
        target_lang="en"
    ).translate(text)

    print("\nTranslated Text:\n")
    print(translated)

    return translated


# =========================
# 11. INGREDIENT PREPROCESSING
# =========================

def preprocess_ingredients(text):

    text = text.lower()

    remove_words = [
        "produced by",
        "company limited",
        "information for food allergies",
        "contains dairy products",
        "important ingredients",
        "ingredients",
        "brand",
        "allergy information",
        "contains",
        "may contain",
        "and may contain"
    ]

    for word in remove_words:
        text = text.replace(word, "")

    # replace slash and full stop with comma
    text = text.replace("/", ",")
    text = text.replace(".", ",")

    # remove percentages like 85%, 1.6%, 0.09%
    text = re.sub(r"\d+(\.\d+)?%", "", text)

    # remove brackets
    text = text.replace("(", ",")
    text = text.replace(")", ",")

    # separate INS codes
    text = re.sub(r"ins\s*(\d+)", r"INS \1", text)

    # split ingredients
    ingredients = re.split(r",|:|;", text)

    clean_ingredients = []

    for item in ingredients:

        item = item.strip()

        if len(item) < 3:
            continue

        clean_ingredients.append(item)

    return clean_ingredients


# =========================
# 12. SVM CONFIDENCE FUNCTION
# =========================

def get_svm_confidence(text):

    decision_score = model.decision_function([text])

    if hasattr(decision_score, "__len__"):
        score = abs(decision_score[0])
    else:
        score = abs(decision_score)

    # Simple pseudo-confidence conversion
    # Higher decision score = more confident
    confidence = min(score / 2, 1.0)

    return confidence


# =========================
# 13. HALAL CLASSIFIER FUNCTION
# =========================

def check_halal(product_text):

    print("\nStep 4: Halal Classification using SVM")

    ingredients = preprocess_ingredients(product_text)

    halal_count = 0
    haram_count = 0
    doubtful_count = 0

    ingredient_results = []

    print("\nIngredient Analysis:")

    for item in ingredients:

        ingredient = item.strip().lower()

        # a) RULE-BASED E-CODE CHECK
        if ingredient in ecode_dict:

            status = ecode_dict[ingredient]
            confidence = 1.0  # E-code check is definitive
            print(f"{ingredient} → {status}")

        # b) SVM MODEL
        else:

            prediction = model.predict([ingredient])[0]

            confidence = get_svm_confidence(ingredient)

            # doubtful threshold
            if confidence < 0.60:
                status = "doubtful"
            else:
                status = prediction

            print(
                f"{ingredient} → {status} "
                f"(SVM confidence: {round(confidence*100, 2)}%)"
            )

        if status == "halal":
            halal_count += 1

        elif status == "haram":
            haram_count += 1

        else:
            doubtful_count += 1

        #save results into database
        ingredient_results.append({
            "ingredient": ingredient,
            "status": status,
            "confidence": round(confidence*100, 2)
        })


    print("\nFinal Product Status:")

    if haram_count > 0:
        final_status = "NON-HALAL"

    elif doubtful_count > 0:
        final_status = "DOUBTFUL"

    else:
        final_status = "HALAL"

    print(final_status)

    print("\nSummary:")
    print(f"Halal ingredients: {halal_count}")
    print(f"NON-HALAL ingredients: {haram_count}")
    print(f"Doubtful ingredients: {doubtful_count}")

    return final_status, ingredient_results


# =========================
# 14. STAFF VERIFICATION FUNCTION
# =========================

def staff_verification():

    print("\n========== STAFF VERIFICATION ==========")

    decision = input(
        "\nStaff decision (Approved/Rejected): "
    ).lower()

    if decision == "approved":
        remarks = input("Enter remarks (optional): ").strip()
        if remarks == "":
            remarks = "Product approved after manual verification."
        return "Approved", remarks

    else:
        remarks = input("Enter remarks (optional): ").strip()
        if remarks == "":
            remarks = "Product rejected after manual verification."
        return "rejected", remarks


# =========================
# 15. FULL PIPELINE FUNCTION
# =========================

def full_pipeline(image_path):

    raw_text = extract_text(image_path)

    cleaned = clean_text(raw_text)

    translated = translate_text(cleaned)

    final_result = check_halal(translated)


    if final_result == "HALAL":

        print("\nProduct approved.")
        print("Proceeding to Market Analysis...")


    elif final_result == "NON-HALAL":

        print("\nProduct rejected.")
        print("Non-halal ingredients detected.")
        print("Please modify ingredients.")


    elif final_result == "DOUBTFUL":

        print("\nHuman intervention required.")
        print("Product contains doubtful ingredients.")

        user_choice = input(
            "\nType 'yes' to Get Verified: "
        ).lower()

        if user_choice == "yes":

            verified_result = staff_verification()

            if verified_result == "HALAL":

                print("\nProceeding to Market Analysis...")

            else:

                print("\nProduct rejected.")


    return final_result


# =========================
# TESTING
# =========================

if __name__ == "__main__":

    image_path = r"C:\Users\USER\OneDrive\Desktop\fyp thai halal ai\thai_ingredient_dataset\8850987101489.jpg"

    full_pipeline(image_path)