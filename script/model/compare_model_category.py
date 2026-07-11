import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline

from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import accuracy_score
from sklearn.metrics import classification_report
from sklearn.metrics import confusion_matrix


# =========================
# LOAD CATEGORY DATASET
# =========================

data = pd.read_csv(
    "dataset/product.csv",
    encoding="latin1"
)

data = data.dropna(
    subset=[
        "Product Title",
        "Ingredients",
        "Category Path"
    ]
)

print("\n-Product Dataset Loaded-")

data["combined_text"] = (
    data["Product Title"].astype(str)
    + " "
    + data["Ingredients"].astype(str)
)

X = data["combined_text"]
y = data["Category Path"]


# =========================
# TRAIN TEST SPLIT
# =========================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)


# =========================
# MODEL LIST
# =========================

models = {
    "Naive Bayes": MultinomialNB(),

    "Logistic Regression": LogisticRegression(
        max_iter=1000
    ),

    "SVM": LinearSVC(),

    "Random Forest": RandomForestClassifier(
        n_estimators=100,
        random_state=42
    )
}


# =========================
# TRAIN + EVALUATE MODELS
# =========================

results = []

for model_name, classifier in models.items():

    print("\n======================================")
    print(f"MODEL: {model_name}")
    print("======================================")

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer()),
        ("classifier", classifier)
    ])

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    accuracy = accuracy_score(
        y_test,
        predictions
    )

    print(f"\nAccuracy: {accuracy * 100:.2f}%")

    print("\nClassification Report:")
    print(
        classification_report(
            y_test,
            predictions
        )
    )

    print("\nConfusion Matrix:")
    print(
        confusion_matrix(
            y_test,
            predictions
        )
    )

    results.append({
        "Model": model_name,
        "Accuracy": round(accuracy * 100, 2)
    })


# =========================
# SUMMARY TABLE
# =========================

results_df = pd.DataFrame(results)

print("\n========== CATEGORY MODEL COMPARISON SUMMARY ==========")
print(
    results_df.sort_values(
        by="Accuracy",
        ascending=False
    )
)