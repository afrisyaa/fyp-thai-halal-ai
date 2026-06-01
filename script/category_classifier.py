import pandas as pd

#ML tools
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report
from sklearn.metrics import accuracy_score

#1. load dataset
data = pd.read_csv("dataset/product.csv", encoding="latin1")
#remove empty product title
data = data.dropna(subset=["Product Title", "Ingredients","Category Path"])
print ("\n-Product Dataset Loaded-")

#2. select input & output

data["combined_text"] = (data["Product Title"].astype(str) + " " + data["Ingredients"].astype(str))
x=data["combined_text"] #input
y=data["Category Path"] #output

#3. split train and test data
x_train, x_test, y_train, y_test = train_test_split(
    x,
    y,
    test_size=0.2, #20% for testing, 80% for training
    random_state=42
)

#4. build naive Bayes model
model = Pipeline([
    ("tfidf", TfidfVectorizer()),
    ("classifier", MultinomialNB())
])

#5. train model
model.fit(x_train, y_train)
print("\n-Naive Bayes Model Trained-")

#6. test model
predictions = model.predict(x_test)
accuracy = accuracy_score(y_test, predictions)

print(f"\nCategory Model Accuracy: {accuracy*100:.2f}%")

print("\nClassification Report:")
print(classification_report(y_test, predictions))

#7. category classifier function
def detect_category(ingredients_text):
    print("\nIngredient:", ingredients_text)

    prediction = model.predict([ingredients_text])[0]
    probabilities = model.predict_proba([ingredients_text])[0]
    confidence = max(probabilities)

    print("Detected Category:", prediction)
    print("Confidence:", round(confidence * 100, 2), "%")

    return prediction
