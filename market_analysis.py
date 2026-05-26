import pandas as pd
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from collections import Counter
from nltk.sentiment.vader import SentimentIntensityAnalyzer # Import VADER
import math

# Load datasets
product_df = pd.read_csv('product.csv')
review_df = pd.read_csv('review.csv')

# Drop duplicated products
product_df.drop_duplicates(subset=['Product Title'], inplace=True)

# Drop missing values
product_df = product_df.dropna(subset=['Current Price'])
review_df = review_df.dropna(subset=['Review Content'])

# Remove RM symbol and convert to float
product_df['Current Price'] = (
    product_df['Current Price']
    .astype(str)
    .str.replace('RM', '', regex=False)
)
product_df['Current Price'] = pd.to_numeric(product_df['Current Price'], errors='coerce')

# Normalized total reviews
max_reviews = product_df['Total Reviews'].max()
product_df['Normalized Reviews'] = (product_df['Total Reviews'] / max_reviews) * 100

# Normalized rating score
product_df['Normalized Rating'] = (product_df['Rating Score'] / 5) * 100

# Calculate demand score
product_df['Demand Score'] = ((product_df['Normalized Reviews'] * 0.75) + (product_df['Normalized Rating'] * 0.25))

# Get the desired info for each food category
category_metrics = product_df.groupby('Category Path').agg(
    average_price=('Current Price', 'mean'),
    max_price=('Current Price', 'max'),
    min_price=('Current Price', 'min'),
    average_rating_score=('Rating Score', 'mean'),
    average_demand_score=('Demand Score', 'mean')
).reset_index()
available_categories = category_metrics['Category Path'].unique()

# SENTIMENT SCORE (20%)
nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('averaged_perceptron_tagger', quiet=True) # Download for POS tagging
nltk.download('averaged_perceptron_tagger_eng', quiet=True) # Download the specific tagger resource
nltk.download('vader_lexicon', quiet=True) # Download VADER lexicon
nltk.download('punkt_tab', quiet=True) # Download for word_tokenize, as indicated by the error
from nltk.tag import pos_tag # Import pos_tag

stop_words = set(stopwords.words('english'))

# Function to analyze sentiment using VADER
sid = SentimentIntensityAnalyzer() # Initialize VADER outside the function for efficiency

def get_sentiment(text):
    scores = sid.polarity_scores(str(text))
    compound_score = scores['compound']
    if compound_score >= 0.05: # VADER's typical threshold for positive
        return 'Positive'
    elif compound_score <= -0.05: # VADER's typical threshold for negative
        return 'Negative'
    else:
        return 'Neutral'

# Get sentiment counts
review_df['Sentiment'] = review_df['Review Content'].apply(get_sentiment)
sentiment_count = review_df['Sentiment'].value_counts()
sentiment_by_category = review_df.groupby('Category')['Sentiment'].value_counts().unstack(fill_value=0)

# Get unique categories for validation
available_categories = category_metrics['Category Path'].unique()

selected_category = None
while selected_category not in available_categories:
    selected_category = input("Enter a food category (e.g., 'Canned Food', 'Instant Food', 'Snack'): ")
    if selected_category not in available_categories:
        print(f"Invalid category. Please choose from: {', '.join(available_categories)}")

# Filter data for the selected category
selected_category_metrics = category_metrics[category_metrics['Category Path'] == selected_category].iloc[0]
selected_sentiment = sentiment_by_category.loc[selected_category] if selected_category in sentiment_by_category.index else pd.Series({'Positive': 0, 'Neutral': 0, 'Negative': 0})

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

# DEMAND SCORE (20%)
# Calculate the max avg demand score for normalization
max_demand_score = category_metrics['average_demand_score'].max()

if max_demand_score > 0:
    percentage_demand_score = (selected_category_metrics['average_demand_score'] / max_demand_score) * 100
else:
    percentage_demand_score = 0.0 # Handle case where max demand  is 0

# RATING SCORE (20%)
rating_score = selected_category_metrics['average_rating_score']*20

# COMPETITION SCORE (20%)
unique_brands = product_df[product_df['Category Path'] == selected_category]['Brand Name'].nunique()

if unique_brands <= 3:
  competition_score = 100
elif unique_brands <= 6:
  competition_score = 80
elif unique_brands <= 9:
  competition_score = 60
elif unique_brands <= 12:
  competition_score = 40
else:
  competition_score = 20

# PRICE SCORE (20%)
category_name = selected_category_metrics['Category Path']
avg_price = selected_category_metrics['average_price']

while True:
    try:
        input_price_str = input(f"Enter the price (RM): ")
        input_price = float(input_price_str)
        break
    except ValueError:
        print("Invalid input. Please enter a numerical value.")

if avg_price > 0:
    price_score = (1 - (abs(input_price - avg_price) / avg_price)) * 100
else:
    price_score = 0.0 # Handle case where max_price is 0

# DISPLAY INFO
print(f"\n===== ANALYSIS FOR {selected_category.upper()} ====")
print(f"Price Score: {price_score:.2f}%")
print(f"Demand Score: {percentage_demand_score:.2f}%")
print(f"Competition Score: {competition_score}%")
print(f"Rating Score: {rating_score:.2f}%")
print(f'Sentiment Score: {percentage_sentiment:.2f}%')

# MARKET ANALYSIS
# Marketability score
market_score = (percentage_demand_score * 0.2) + (price_score * 0.2) + (rating_score * 0.2) + (percentage_sentiment * 0.2) + (competition_score * 0.2)
print(f"\nMarketability Score: {market_score:.2f}%")

if market_score >= 75:
    print("High potential in Malaysian market")
elif market_score >= 50:
    print("Moderate potential in Malaysian market, need a few improvement in some areas.")
else:
    print("Low potential in Malaysian market, need significant changes in some areas for improvement.")

# Suggested price
print("\nSuggested Pricing:")
avg_market_price = selected_category_metrics['average_price']
suggested_price_plus = avg_market_price * 1.25 # to keep within 75%
suggested_price_minus = avg_market_price * 0.75
print(f"RM{suggested_price_minus:.2f} – RM{suggested_price_plus:.2f}")

# Common Words (Adjective)
positive_reviews_category_filtered = review_df[
        (review_df['Category'] == selected_category) &
        (review_df['Sentiment'] == 'Positive')
    ]['Review Content']

common_adjectives = []
adjective_list = [] # Store only adjectives

if not positive_reviews_category_filtered.empty:
    positive_text = ' '.join(positive_reviews_category_filtered.astype(str))
    words = word_tokenize(positive_text.lower())
    filtered_words = [word for word in words if word.isalpha() and word not in stop_words]

    # Perform POS tagging and filter for adjectives
    tagged_words = pos_tag(filtered_words)
    adjective_words = [word for word, tag in tagged_words if tag.startswith('JJ')]

    # Get the most common adjective words
    count_adjectives = Counter(adjective_words)
    common_adjectives = count_adjectives.most_common(5)
    adjective_list = [word for word, count in common_adjectives]

# Market Gap
print(f"\nMarket Gap:")
market_gap_suggestion = "Further analysis needed to identify specific market gaps."
if 'creamy' in adjective_list and price_score >= 50:
    market_gap_suggestion = "Focus on texture profiles."
elif 'fresh' in adjective_list:
    market_gap_suggestion = "Prioritize the freshness of the food."
elif 'healthy' in adjective_list:
    market_gap_suggestion = "Healthy food options."
elif 'convenient' in adjective_list:
    market_gap_suggestion = "Convenient meal solutions."
elif 'delicious' in adjective_list or 'tasty' in adjective_list:
    market_gap_suggestion = "Focus on taste and flavor profiles."
print(market_gap_suggestion)

print(f"\nReasons people like {selected_category}:")

if not positive_reviews_category_filtered.empty:
    if common_adjectives:
        for word, count in common_adjectives:
            print(f"  - {word}")
    else:
        print("  No common adjectives found for positive reviews.")
else:
    print(f"\nCategory: {selected_category}")
    print("  No positive reviews available for this category.")
