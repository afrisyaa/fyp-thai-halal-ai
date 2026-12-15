# SENTIMENT SCORE (20%)
import pandas as pd
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer # Import VADER

nltk.download('vader_lexicon', quiet=True) # Download VADER lexicon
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
    
def calculate_sentiment_scores(review_df, selected_category):
    #apply sentiment
    review_df['Sentiment'] = review_df['Review Content'].apply(get_sentiment)
    sentiment_by_category = (
        review_df.groupby('Category')['Sentiment'].value_counts().unstack(fill_value=0)
    )

    #selected category
    if selected_category in sentiment_by_category.index:
        selected_sentiment = sentiment_by_category.loc[selected_category]
    else:
        selected_sentiment = pd.Series({
            'Positive': 0,
            'Neutral': 0,
            'Negative': 0
        })

    #count sentiment
    positive_reviews = selected_sentiment.get('Positive', 0)
    neutral_reviews = selected_sentiment.get('Neutral', 0)
    negative_reviews = selected_sentiment.get('Negative', 0)

    total_reviews = positive_reviews + neutral_reviews + negative_reviews

    #calculate percentage
    if total_reviews > 0:
        raw_sentiment_score = (positive_reviews - negative_reviews) / total_reviews
        avg_sentiment_score = (raw_sentiment_score + 1) / 2
        percentage_sentiment = avg_sentiment_score * 100
    else:
        percentage_sentiment = 50

    return percentage_sentiment
