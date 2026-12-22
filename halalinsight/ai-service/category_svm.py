import pandas as pd
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent / "dataset"

# ML tools
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report
from sklearn.metrics import accuracy_score


# =========================
# 1. LOAD DATASET
# =========================

data = pd.read_csv(DATASET_DIR / "product.csv", encoding="latin1")

data = data.dropna(
    subset=[
        "Product Title",
        "Ingredients",
        "Category Path"
    ]
)

print("\n-Product Dataset Loaded-")

# extra training data: real Thai/SE-Asian product labels from Open Food Facts
# (built by script/fetch/build_category_training.py). The Shopee listings alone scored 93.8% on themselves
# but only 52.6% on real uploaded labels; with these added, real-label accuracy is 84.2%.
try:
    off_data = pd.read_csv(DATASET_DIR / "category_training_off.csv").dropna(
        subset=["Product Title", "Ingredients", "Category Path"]
    )
    data = pd.concat(
        [data, off_data[["Product Title", "Ingredients", "Category Path"]]],
        ignore_index=True
    )
    print(f"-Open Food Facts Training Data Added ({len(off_data)} products)-")
except FileNotFoundError:
    print("-Open Food Facts training data not found: Shopee data only-")


# =========================
# 2. SELECT INPUT & OUTPUT
# =========================

data["combined_text"] = (
    data["Product Title"].astype(str)
    + " "
    + data["Ingredients"].astype(str)
)

x = data["combined_text"]
y = data["Category Path"]


# =========================
# 3. SPLIT TRAIN AND TEST DATA
# =========================

x_train, x_test, y_train, y_test = train_test_split(
    x,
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

model.fit(x_train, y_train)

print("\n-SVM Category Model Trained-")


# =========================
# 6. TEST MODEL
# =========================

predictions = model.predict(x_test)

accuracy = accuracy_score(
    y_test,
    predictions
)

print(f"\nCategory SVM Model Accuracy: {accuracy*100:.2f}%")

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        predictions
    )
)


# =========================
# 7. CATEGORY CLASSIFIER FUNCTION
# =========================

def detect_category(ingredients_text):

    print("\nIngredient:", ingredients_text)

    prediction = model.predict([ingredients_text])[0]

    # SVM confidence replacement
    decision_scores = model.decision_function([ingredients_text])

    if len(decision_scores.shape) > 1:
        confidence_score = max(decision_scores[0])
    else:
        confidence_score = abs(decision_scores[0])

    print("Detected Category:", prediction)
    print("SVM Decision Score:", round(confidence_score, 2))

    return prediction


# =========================
# TEST FUNCTION
# =========================

if __name__ == "__main__":

    test_text = "wheat flour palm oil sugar chili seasoning"

    detect_category(test_text)
    