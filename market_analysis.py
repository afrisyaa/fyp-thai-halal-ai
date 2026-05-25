import pandas as pd
import matplotlib.pyplot as plt
from textblob import TextBlob
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from collections import Counter

# Load datasets
product_df = pd.read_csv('product_lazada.csv')
review_df = pd.read_csv('review_lazada.csv')

# Remove RM symbol and convert to float
product_df['Current Price'] = (
    product_df['Current Price']
    .astype(str)
    .str.replace('RM', '', regex=False)
)
product_df['Current Price'] = pd.to_numeric(product_df['Current Price'], errors='coerce')

# Remove missing values
product_df = product_df.dropna(subset=['Current Price'])
review_df = review_df.dropna(subset=['Review Content'])

# Calculate Demand Score (as previously defined)
product_df['Demand Score'] = (
    (product_df['Total Reviews'] * 0.6) +
    ((product_df['Rating Score'] * 20) * 0.4)
)

# Function to analyze sentiment (as previously defined)
def get_sentiment(text):
    analysis = TextBlob(str(text))
    polarity = analysis.sentiment.polarity
    if polarity > 0:
        return 'Positive'
    elif polarity < 0:
        return 'Negative'
    else:
        return 'Neutral'

nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)

stop_words = set(stopwords.words('english'))

# Apply sentiment analysis and get counts (as previously defined)
review_df['Sentiment'] = review_df['Review Content'].apply(get_sentiment)
sentiment_count = review_df['Sentiment'].value_counts()
# --- End of re-definition ---

category_metrics = product_df.groupby('Category Path').agg(
    average_price=('Current Price', 'mean'),
    max_price=('Current Price', 'max'),
    min_price=('Current Price', 'min'),
    average_rating_score=('Rating Score', 'mean'),
    average_demand_score=('Demand Score', 'mean')
).reset_index()

sentiment_by_category = review_df.groupby('Category')['Sentiment'].value_counts().unstack(fill_value=0)

# Get unique categories for validation
available_categories = category_metrics['Category Path'].unique()

selected_category = None
while selected_category not in available_categories:
    selected_category = input("Enter a food category (e.g., 'Canned Food', 'Dried Fruits', 'Instant Food'): ")
    if selected_category not in available_categories:
        print(f"Invalid category. Please choose from: {', '.join(available_categories)}")

# Filter data for the selected category
selected_category_metrics = category_metrics[category_metrics['Category Path'] == selected_category].iloc[0]
selected_sentiment = sentiment_by_category.loc[selected_category] if selected_category in sentiment_by_category.index else pd.Series({'Positive': 0, 'Neutral': 0, 'Negative': 0})

print(f"\n===== ANALYSIS FOR {selected_category.upper()} =====")

print('\n===== SENTIMENT SCORES =====')
positive_reviews = selected_sentiment.get('Positive', 0)
neutral_reviews = selected_sentiment.get('Neutral', 0)
negative_reviews = selected_sentiment.get('Negative', 0)

total_reviews = positive_reviews + neutral_reviews + negative_reviews

if total_reviews > 0:
    raw_sentiment_score = (positive_reviews - negative_reviews) / total_reviews
    avg_sentiment_score = (raw_sentiment_score + 1) / 2
    percentage_sentiment = avg_sentiment_score * 100
else:
    percentage_sentiment = 50.0 # Default to neutral (50%) if no reviews

print(f'{selected_category}: {percentage_sentiment:.2f}%')

print('\n===== RATING SCORES =====')
rating_score = selected_category_metrics['average_rating_score']*20
print(f"{selected_category}: {rating_score:.2f}%")

print('\n===== DEMAND SCORES =====')
# Calculate the maximum average demand score for normalization
max_demand_score = category_metrics['average_demand_score'].max()

if max_demand_score > 0:
    percentage_demand_score = (selected_category_metrics['average_demand_score'] / max_demand_score) * 100
else:
    percentage_demand_score = 0.0 # Handle case where max_demand_score is 0
print(f"{selected_category}: {percentage_demand_score:.2f}%")

print('\n===== PRICE SCORES =====')
category_name = selected_category_metrics['Category Path']
max_price = selected_category_metrics['max_price']

while True:
    try:
        input_price_str = input(f"Enter your price for {category_name} (RM): ")
        input_price = float(input_price_str)
        break
    except ValueError:
        print("Invalid input. Please enter a numerical value for the price.")

if max_price > 0:
    percentage_of_max = (input_price / max_price) * 100
else:
    percentage_of_max = 0.0 # Handle case where max_price is 0

price_score = 100 - percentage_of_max
print(f"{price_score:.2f}%")

market_score = (percentage_demand_score * 0.3) + (price_score * 0.3) + (rating_score * 0.2) + (percentage_sentiment * 0.2)
print(f"\n===== MARKET SCORE FOR {selected_category.upper()} =====")
print(f"Market Score: {market_score:.2f}%")

print(f"\n===== WHY PEOPLE LIKE {selected_category.upper()} =====")
positive_reviews_category = review_df[
        (review_df['Category'] == selected_category) &
        (review_df['Sentiment'] == 'Positive')
    ]['Review Content']

if not positive_reviews_category.empty:
    # Combine all positive review content for the category
    all_positive_text = ' '.join(positive_reviews_category.astype(str))

    # Tokenize the text
    words = word_tokenize(all_positive_text.lower())

    # Remove stopwords and non-alphabetic words
    filtered_words = [word for word in words if word.isalpha() and word not in stop_words]

    # Get the most common words
    word_counts = Counter(filtered_words)
    most_common_words = word_counts.most_common(5) # Display top 5 common words

    if most_common_words:
        for word, count in most_common_words:
            print(f"  - {word}")
    else:
        print("  No common words found for positive reviews.")
else:
    print(f"\nCategory: {selected_category}") # Changed 'category' to 'selected_category'
    print("  No positive reviews available for this category.")