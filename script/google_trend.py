from pytrends.request import TrendReq
import time

# function to get trend score
def get_trend_score(category):

    print("\nChecking Google Trend...")

    keyword = category

    try:
        # Connect to Google Trends inside the function
        # This prevents the whole system from crashing during import
        pytrends = TrendReq(
            hl='en-US',
            tz=-480, # Malaysia timezone offset in minutes (UTC+8)
            timeout=(10, 25)
        )

        time.sleep(3)  # to avoid rate limit

        # Malaysia trend last 12 months
        pytrends.build_payload(
            [keyword],
            cat=0,
            timeframe='today 12-m',
            geo='MY'
        )

        # get trend data
        trend_data = pytrends.interest_over_time()

        # check if data exists
        if not trend_data.empty:

            avg_score = trend_data[keyword].mean()

            print(
                f"Average Google Trend Score for '{category}': "
                f"{round(avg_score, 2)}"
            )

            return avg_score

        else:

            print("No trend data found")
            return 50

    except Exception as e:

        print("Google Trend error:", e)
        print("Using fallback trend score: 50")

        return 50