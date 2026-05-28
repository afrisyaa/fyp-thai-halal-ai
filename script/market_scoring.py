#demand score
def calculate_category_demand_score(category_metrics, selected_category):
    # Calculate the max avg demand score for normalization
    selected_category_metrics = category_metrics[category_metrics['Category Path'] == selected_category].iloc[0]
    max_demand_score = category_metrics['average_demand_score'].max()

    if max_demand_score > 0:
        percentage_demand_score = (selected_category_metrics['average_demand_score'] / max_demand_score) * 100
    else:
        percentage_demand_score = 0.0 # Handle case where max demand  is 0

    return percentage_demand_score

#rating score
def calculate_rating_score(selected_category_metrics):
    return(
    selected_category_metrics['average_rating_score']*20
    )

#competition score
def calculate_competition_score(product_df, selected_category):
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

    return competition_score

    
#final marketability
def calculate_marketability_score(trend_score, sentiment_score, demand_score, rating_score, competition_score):

    marketability_score = (
        trend_score * 0.25 +
        sentiment_score * 0.2 +
        demand_score * 0.30 +
        rating_score * 0.15 +
        competition_score * 0.10 
    )
    return marketability_score