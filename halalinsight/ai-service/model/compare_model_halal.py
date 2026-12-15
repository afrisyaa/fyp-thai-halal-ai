import argparse

import pandas as pd

from sklearn.model_selection import StratifiedKFold, cross_validate, cross_val_predict
from sklearn.feature_extraction.text import TfidfVectorizer

from sklearn.pipeline import Pipeline

from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import classification_report, confusion_matrix

# Compares 4 halal models with stratified k-fold cross-validation.
# Run from the project root:  python script\model\compare_model_halal.py
# Note: halal_dataset.csv holds WHOLE ingredient lists, while the system classifies one ingredient at a time
# (after the E-code / keyword / known-halal checks). Use this for model selection; report the system's halal
# accuracy from the full pipeline on the supervisor-checked gold set instead.

ap = argparse.ArgumentParser()
ap.add_argument("--folds", type=int, default=5)
ap.add_argument("--all-matrices", action="store_true",
                help="show the report and confusion matrix for every model, not only the best one")
args = ap.parse_args()


# =========================
# LOAD DATASET
# =========================

data = pd.read_csv("dataset/halal_dataset.csv")

print("\n-Halal Dataset Loaded-")

X = data["text"].astype(str)
y = data["label"]

print(f"{len(data)} rows, labels: {y.value_counts().to_dict()}")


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
        random_state=42,
        n_jobs=-1
    )
}


def make_pipeline(classifier):
    return Pipeline([
        ("tfidf", TfidfVectorizer()),
        ("classifier", classifier)
    ])


# =========================
# K-FOLD CROSS-VALIDATION
# =========================

# every row is tested exactly once; stratified keeps the halal/haram ratio the same in each fold
folds = StratifiedKFold(n_splits=args.folds, shuffle=True, random_state=42)

results = []

for model_name, classifier in models.items():

    print(f"\nRunning {args.folds}-fold CV: {model_name} ...", flush=True)

    scores = cross_validate(
        make_pipeline(classifier),
        X,
        y,
        cv=folds,
        scoring=["accuracy", "f1_macro"]
    )

    results.append({
        "Model": model_name,
        "Accuracy (%)": round(scores["test_accuracy"].mean() * 100, 2),
        "Macro-F1 (%)": round(scores["test_f1_macro"].mean() * 100, 2),
        "F1 std (+/-)": round(scores["test_f1_macro"].std() * 100, 2)
    })


# =========================
# SUMMARY TABLE
# =========================

results_df = pd.DataFrame(results).sort_values(by="Macro-F1 (%)", ascending=False)

print("\n========== HALAL MODEL COMPARISON SUMMARY ==========")
print(f"({args.folds}-fold stratified cross-validation, mean over folds)\n")
print(results_df.to_string(index=False))


# =========================
# DETAIL: BEST MODEL (OR ALL MODELS)
# =========================

best_name = results_df.iloc[0]["Model"]
labels = sorted(y.unique())

for model_name in (results_df["Model"] if args.all_matrices else [best_name]):

    print(f"\nPredicting with {model_name} ...", flush=True)
    # each row predicted by the fold model that did NOT see it during training
    predictions = cross_val_predict(make_pipeline(models[model_name]), X, y, cv=folds)

    title = f"BEST MODEL: {model_name}" if model_name == best_name else f"MODEL: {model_name}"
    print(f"\n========== {title} ==========")
    print("\nClassification Report:")
    print(classification_report(y, predictions, labels=labels))

    print("Confusion Matrix (rows = true, columns = predicted):")
    print(pd.DataFrame(confusion_matrix(y, predictions, labels=labels), index=labels, columns=labels))
