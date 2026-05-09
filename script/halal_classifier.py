import pandas as pd

# Machine learning tools
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report

# Load kaggle dataset
data = pd.read_csv(r"C:\Users\USER\OneDrive\Desktop\fyp thai halal ai\dataset\halal_dataset.csv") #ltk r sbb window punya path dia pakai \
# Show first rows
print(data.head())

# Input and output
X = data["text"] #input
y = data["label"] #output

# Split train and test data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,  #80% for testing, 20% for training
    random_state=42
)

# Create ML pipeline
model = Pipeline([
    ("tfidf", TfidfVectorizer()),
    ("classifier", MultinomialNB())
])

# Train model
model.fit(X_train, y_train)

# Predict test data
predictions = model.predict(X_test)

# Evaluate naive Bayes model
print("\nClassification Report:") 
print(classification_report(y_test, predictions))   #ni dia bagi performance metrics


#load ecodes dataset
ecodes = pd.read_csv(r"C:\Users\USER\OneDrive\Desktop\fyp thai halal ai\dataset\ecodes.csv")

ecode_dict = dict(zip(ecodes["ecode"], ecodes["status"]))
print("\n--- E-CODE SYSTEM READY ---")
print("Sample:", ecodes.head())

#function for checking halal status of a product (mixed both kaggle and ecodes dataset)
def check_halal(ingredient):
    
    print("\n========================")
    print("INPUT:", ingredient)

    # STEP 1: RULE-BASED (E-CODE)
    if ingredient in ecode_dict:
        print("Method: Rule-Based (E-Code)")
        print("Result:", ecode_dict[ingredient])
        return

    # STEP 2: ML MODEL (Naive Bayes)
    print("Method: Naive Bayes ML Model")
    result = model.predict([ingredient])
    print("Result:", result[0])

    #test with some ingredients
check_halal("E120")  #Expected: Haram (Rule-Based)
check_halal("E300")  #Expected: Halal (Rule-Based)
check_halal("E120")
check_halal("pork gelatin")
check_halal("soy lecithin")