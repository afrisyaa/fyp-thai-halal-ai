from pytrends.request import TrendReq
import time

#connect to Google Trend
pytrends=TrendReq(hl='en-US', tz=360)

#function to get trend score
def get_trend_score(category):
    print("\nChecking Google Trend...")

     #keyword to search
    keyword=category
    
    try:
       
        time.sleep(5) #to avoid rate limit

        #malaysia trend last 12 months
        pytrends.build_payload ([keyword], cat=0, timeframe='today 12-m', geo='MY')

        #get trend data
        trend_data=pytrends.interest_over_time()
        
        #check if data exist
        if not trend_data.empty:
            #calculate average trend score
            avg_score=trend_data[keyword].mean()
            print(f"Average Google Trend Score for '{category}': {round(avg_score,2)}")
            
            #trend interpretation status
            if avg_score >= 70:
                print("Trend Status: Highly Trending")
            elif avg_score >= 40:
                print("Trend Status: Moderately Trending")
            else:
                print("Trend Status: Low Interest")

            return avg_score
        else:
            print("No trend data found")
            return 0
    except Exception as e:
        print("Google Trend error:",e)
        return 50
