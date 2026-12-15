import pandas as pd
from pathlib import Path
from category_svm import detect_category
from google_trend import get_trend_score
from sentiment_analysis import calculate_sentiment_scores
from market_scoring import *
from customer_preference import analyze_customer_preferences


def analyze_market(ingredient_text, category=None):

    #1. load dataset
    dataset_dir = Path(__file__).resolve().parent / "dataset"
    product_df = pd.read_csv(dataset_dir / "product.csv", encoding="latin1")
    review_df = pd.read_csv(dataset_dir / "review.csv")

    print("Datasets loaded successfully!")

    #2. data cleaning
    product_df.drop_duplicates(subset=['Product Title'], inplace=True)

    product_df = product_df.dropna(subset=['Current Price'])
    review_df = review_df.dropna(subset=['Review Content'])

    #remove RM
    product_df['Current Price'] = (
        product_df['Current Price']
        .astype(str)
        .str.replace('RM', '', regex=False)
    )

    product_df['Current Price'] = pd.to_numeric(
        product_df['Current Price'],
        errors='coerce'
    )

    print("Data cleaning completed!")

    #3. demand score prep
    max_reviews = product_df['Total Reviews'].max()

    product_df['Normalized Reviews'] = (
        product_df['Total Reviews'] / max_reviews
    ) * 100

    product_df['Normalized Rating'] = (
        product_df['Rating Score'] / 5
    ) * 100

    product_df['Demand Score'] = (
        (product_df['Normalized Reviews'] * 0.6) +
        (product_df['Normalized Rating'] * 0.4)
    )

    print("Demand score calculated!")

    #4. category metrics
    category_metrics = product_df.groupby('Category Path').agg(
        average_price=('Current Price', 'mean'),
        max_price=('Current Price', 'max'),
        min_price=('Current Price', 'min'),
        average_rating_score=('Rating Score', 'mean'),
        average_demand_score=('Demand Score', 'mean')
    ).reset_index()

    print("Category metrics calculated!")

    #5. detect category
    # use the category already decided by the workflow; only predict if none was supplied
    selected_category = category if category else detect_category(ingredient_text)

    print("\nDetected Category:", selected_category)

    #6. google trend
    trend_score = get_trend_score(selected_category)

    #7. sentiment
    percentage_sentiment = calculate_sentiment_scores(
        review_df,
        selected_category
    )

    #8. selected category data
    matched = category_metrics[
        category_metrics['Category Path'] == selected_category
    ]
    if matched.empty:
        raise ValueError(
            f"Category '{selected_category}' has no usable market data after cleaning"
        )
    selected_category_metrics = matched.iloc[0]
    # average category price
    avg_price = selected_category_metrics['average_price']

    #9. demand score
    demand_score = calculate_category_demand_score(
        category_metrics,
        selected_category
    )

    #10. rating score
    rating_score = calculate_rating_score(
        selected_category_metrics
    )

    #11. competition score
    competition_score = calculate_competition_score(
        product_df,
        selected_category
    )


    #13. final marketability
    marketability_score = calculate_marketability_score(
        trend_score,
        percentage_sentiment,
        demand_score,
        rating_score,
        competition_score,
    )

    #14. print results
    print(f"\n===== ANALYSIS FOR {selected_category.upper()} =====")

    print(f"Google Trend Score: {trend_score:.2f}%")
    print(f"Sentiment Score: {percentage_sentiment:.2f}%")
    print(f"Demand Score: {demand_score:.2f}%")
    print(f"Rating Score: {rating_score:.2f}%")
    print(f"Competition Score: {competition_score:.2f}%")
    print(f"\nFinal Marketability Score: {marketability_score:.2f}%")

    #15. status
    if marketability_score >= 75:
        marketability_status = "High potential in Malaysian market"

    elif marketability_score >= 50:
        marketability_status = "Moderate potential in Malaysian market"

    else:
        marketability_status = "Low potential in Malaysian market"

    print(f"Marketability Status: {marketability_status}")

    #16. suggested price
    suggested_price_plus = avg_price * 1.25
    suggested_price_minus = avg_price * 0.75

    print(
        f"\nSuggested Price Range: "
        f"RM{suggested_price_minus:.2f} – "
        f"RM{suggested_price_plus:.2f}"
    )

    #17. customer preference
    top_preferences = analyze_customer_preferences(
        review_df,
        selected_category
    )

    #IMPORTANT
    return {
        "category": selected_category,
        "average_price": float(avg_price),
        "average_rating": float(rating_score),
        "trend_score": float(trend_score),
        "sentiment_score": float(percentage_sentiment),
        "demand_score": float(demand_score),
        "competition_score": float(competition_score),
        "marketability_score": float(marketability_score),
        "marketability_status": marketability_status,
        # not stored in MySQL; given to the recommendation so it can use real data instead of guessing
        "suggested_price_min": float(suggested_price_minus),
        "suggested_price_max": float(suggested_price_plus),
        "top_preferences": list(top_preferences or [])
    }

