import pandas as pd

# Machine learning tools
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report

# Load kaggle dataset
data = pd.read_csv(r"C:\Users\USER\OneDrive\Desktop\fyp thai halal ai\dataset\halal_dataset.csv") #ltk r sbb window punya path dia pakai \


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



#HALAL CLASSIFIER FUNCTION
def check_halal(product_text):
    
    print("\n========================")
    print("PRODUCT INPUT:", product_text)

 # Split ingredients using comma
    ingredients = product_text.split(",")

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

        # 1. RULE-BASED (E-CODE)
        if ingredient in ecode_dict:
            status = ecode_dict[ingredient]
           
            print(f"{ingredient} → {status}")
            # ingredient_results.append(status)
            # print("\n")
            

        # 2. ML MODEL (Naive Bayes)
        else:
            # Predict halal/haram label
            prediction = model.predict([ingredient])[0]
            # Get confidence probability
            probabilities = model.predict_proba([ingredient])[0]
            # Get highest confidence score
            confidence = max(probabilities)
           
            if confidence < 0.60:
                status= "doubtful"
            else:
        
                status= prediction

            print(f"{ingredient} → {status} (confidence: {round(confidence*100,2)}%)")

        #Store result
        ingredient_results.append((ingredient, status))
        
        #Count halal/haram/doubtful
        if status == "halal":
            halal_count += 1
        elif status == "haram":
            haram_count += 1
        else:
            doubtful_count += 1
            
    # Final product status 
    print("\nFINAL PRODUCT STATUS")

    if haram_count > 0:
        final_status = "haram"

    elif doubtful_count > 0 and haram_count == 0:
        final_status = "doubtful"

    else:
        final_status = "halal"

    print(f"Product Status: ",final_status)
    print("\nSummary:")
    print("Halal:", halal_count)
    print("Haram:", haram_count)
    print("Doubtful:", doubtful_count)

    return final_status, ingredient_results
