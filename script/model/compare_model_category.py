import argparse

import pandas as pd

from sklearn.model_selection import StratifiedKFold, cross_validate, cross_val_predict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline

from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import classification_report
from sklearn.metrics import confusion_matrix

# Compares 4 category models with stratified k-fold cross-validation.
# Run from the project root:  python script\model\compare_model_category.py
# With only ~20 products per category, a single 80/20 split tests ~4 products per category, so its accuracy
# mostly reflects which products landed in the test set. k-fold tests every product once and shows the spread.

ap = argparse.ArgumentParser()
ap.add_argument("--folds", type=int, default=5)
ap.add_argument("--shopee-only", action="store_true", help="old behaviour: train on dataset/product.csv only")
ap.add_argument("--all-matrices", action="store_true",
                help="show the report and confusion matrix for every model, not only the best one")
args = ap.parse_args()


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

# same training data as the system's category model (script/category_svm.py): Shopee + Open Food Facts
if not args.shopee_only:
    try:
        off_data = pd.read_csv("dataset/category_training_off.csv").dropna(
            subset=["Product Title", "Ingredients", "Category Path"]
        )
        data = pd.concat([data, off_data[["Product Title", "Ingredients", "Category Path"]]], ignore_index=True)
        print(f"-Open Food Facts Training Data Added ({len(off_data)} products)-")
    except FileNotFoundError:
        print("-Open Food Facts training data not found: Shopee data only-")

data["combined_text"] = (
    data["Product Title"].astype(str)
    + " "
    + data["Ingredients"].astype(str)
)

X = data["combined_text"]
y = data["Category Path"]

print(f"{len(data)} products, {y.nunique()} categories: {y.value_counts().to_dict()}")

if y.value_counts().min() < args.folds:
    raise SystemExit(f"Every category needs at least {args.folds} products for {args.folds}-fold CV "
                     f"(smallest has {y.value_counts().min()}). Use --folds with a smaller number.")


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


def make_pipeline(classifier):
    return Pipeline([
        ("tfidf", TfidfVectorizer()),
        ("classifier", classifier)
    ])


# =========================
# K-FOLD CROSS-VALIDATION
# =========================

# every product is tested exactly once; stratified keeps each category's share the same in every fold
folds = StratifiedKFold(n_splits=args.folds, shuffle=True, random_state=42)

results = []

for model_name, classifier in models.items():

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

print("\n========== CATEGORY MODEL COMPARISON SUMMARY ==========")
print(f"({args.folds}-fold stratified cross-validation, mean over folds)\n")
print(results_df.to_string(index=False))


# =========================
# DETAIL: BEST MODEL (OR ALL MODELS)
# =========================

best_name = results_df.iloc[0]["Model"]
labels = sorted(y.unique())

for model_name in (results_df["Model"] if args.all_matrices else [best_name]):

    # each product predicted by the fold model that did NOT see it during training
    predictions = cross_val_predict(make_pipeline(models[model_name]), X, y, cv=folds)

    title = f"BEST MODEL: {model_name}" if model_name == best_name else f"MODEL: {model_name}"
    print(f"\n========== {title} ==========")
    print("\nClassification Report:")
    print(classification_report(y, predictions, labels=labels))

    print("Confusion Matrix (rows = true, columns = predicted):")
    print(pd.DataFrame(confusion_matrix(y, predictions, labels=labels), index=labels, columns=labels))
