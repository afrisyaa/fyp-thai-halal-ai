import pandas as pd
import re 

#ocr
from typhoon_ocr import ocr_document
from deep_translator import GoogleTranslator

# Machine learning tools
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report
from sklearn.metrics import accuracy_score

# 1. load dataset
data = pd.read_csv(r"C:\Users\USER\OneDrive\Desktop\fyp thai halal ai\dataset\halal_dataset.csv") #ltk r sbb window punya path dia pakai \
print("\n-Halal Dataset Loaded-")

#2. prepare training data
X = data["text"] #input
y = data["label"] #output

# Split train and test data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,  
    random_state=42
)

#3. Build naive Bayes model
model = Pipeline([
    ("tfidf", TfidfVectorizer()),
    ("classifier", MultinomialNB())
])
# Train model
model.fit(X_train, y_train)
print("\n-Naive Bayes Model Trained-")

# Test halal model
predictions = model.predict(X_test)
accuracy = accuracy_score(y_test, predictions)

print(f"\nHalal Model Accuracy: {accuracy*100:.2f}%")

print("\nHalal Classification Report:")
print(classification_report(y_test, predictions))


#4. load ecodes dataset
ecodes = pd.read_csv(r"C:\Users\USER\OneDrive\Desktop\fyp thai halal ai\dataset\ecodes.csv")

ecode_dict = dict(zip(ecodes["ecode"], ecodes["status"]))
print("\n-E-Code sysytem ready-")

#5. ocr function
def extract_text(image_path):

    print("\nStep 1: OCR Extraction")
    # OCR using Typhoon
    text = ocr_document(
        image_path,
        model="typhoon-ocr",
        figure_language="Thai",
        task_type="v1.5",
        api_key="sk-kNWbdtO81BBUEUMvMBLq6D8M6jfD7qJLi9tYCb49Zncv8frW"
    )

    print("\nRaw OCR Text: \n")
    print(text)

    return text

#6. text cleaning function
def clean_text(text):
    print("\nStep 2: Cleaning Extracted Text")
    # remove HTML tags
    text = re.sub(r"<.*?>", " ", text)

    # remove extra space
    text = re.sub(r"\s+", " ", text)

    cleaned = text.strip()
    print("\nCleaned Text: \n")
    print(cleaned)

    return cleaned

#7. translation function
def translate_text(text):
    print("\nStep 3: Translating to English")
    translated = GoogleTranslator(
        source_lang='th',
        target_lang='en'
    ).translate(text)

    print("\nTranslated Text: \n")
    print(translated)

    return translated
#8. ingredient preprocessing function
def preprocess_ingredients(text):

    # lower case
    text = text.lower()

    # remove company/manufacturer info
    remove_words = [
        "produced by",
        "company limited",
        "information for food allergies",
        "contains dairy products",
        "important ingredients",
        "brand",
    ]

    for word in remove_words:
        text = text.replace(word, "")

    # remove percentages
    text = re.sub(r"\d+%", "", text)

    # remove brackets
    text = text.replace("(", ",")
    text = text.replace(")", ",")

    # separate INS codes
    text = re.sub(r"ins\s*(\d+)", r"INS \1", text)

    # split ingredients
    ingredients = re.split(r",|:|;", text)

    # clean empty items
    clean_ingredients = []

    for item in ingredients:

        item = item.strip()

        # remove short useless text
        if len(item) < 3:
            continue

        clean_ingredients.append(item)

    return clean_ingredients

#8. halal classifier function
def check_halal(product_text):
    
    print("\nStep 4: Halal Classification")
    # print("PRODUCT INPUT:", product_text)

    ingredients = preprocess_ingredients(product_text)

    halal_count=0
    haram_count=0
    doubtful_count=0
    # Store all ingredient results
    ingredient_results = []
    print("\nIngredient Analysis:")

    # Check ingredients one by one
    for item in ingredients:

        # Remove extra spaces
        ingredient = item.strip().lower()

        # a) RULE-BASED (E-CODE)
        if ingredient in ecode_dict:
            status = ecode_dict[ingredient]
           
            print(f"{ingredient} → {status}")
           
        # b) ML MODEL (Naive Bayes)
        else:
            # Predict halal/haram label
            prediction = model.predict([ingredient])[0]
            # Get confidence probability
            probabilities = model.predict_proba([ingredient])[0]
            # Get highest confidence score
            confidence = max(probabilities)
           
           #doubtful threshold
            if confidence < 0.60:
                status= "doubtful"
            else:
        
                status= prediction

            print(f"{ingredient} → {status} (confidence: {round(confidence*100,2)}%)")

        #Counting status
        if status == "halal":
            halal_count += 1
        elif status == "haram":
            haram_count += 1
        else:
            doubtful_count += 1

    #final product status
    print("\nFinal Product Status:")
    if haram_count > 0:
        final_status=("HARAM")
    elif doubtful_count > 0:
        final_status=("DOUBTFUL")
    else:
        final_status=("HALAL")

    print(final_status)

    print("\nSummary:")
    print(f"Halal ingredients: {halal_count}")
    print(f"Haram ingredients: {haram_count}")
    print(f"Doubtful ingredients: {doubtful_count}")

    return final_status

# STAFF VERIFICATION FUNCTION

def staff_verification():

    print("\n========== STAFF VERIFICATION ==========")

    decision = input(
        "\nStaff decision (halal/haram): "
    ).lower()

    if decision == "halal":

        print("\nFINAL VERIFICATION: HALAL")
        print("Product approved.")
        print("Proceed to Market Analysis.")

        return "HALAL"

    else:

        print("\nFINAL VERIFICATION: HARAM")
        print("Product rejected.")
        print("Ingredient modification required.")

        return "HARAM"

#9. Full pipeline function
def full_pipeline(image_path):
    raw_text = extract_text(image_path)
    cleaned = clean_text(raw_text)
    translated = translate_text(cleaned)
    final_result = check_halal(translated)

    # ====================================
    # SYSTEM DECISION FLOW
    # ====================================

    if final_result == "HALAL":

        print("\nProduct approved.")
        print("Proceeding to Market Analysis...")

    elif final_result == "HARAM":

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

