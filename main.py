# Create a "Macro Trend Signal Engine" CLI tool using the public Wikimedia Pageviews API.

# The program should accept two command-line arguments:
# --article (string)
# --days (integer)
# The --article argument must be one of the following exact Wikipedia slugs:

# Health_Insurance_Portability_and_Accountability_Act
# General_Data_Protection_Regulation
# California_Consumer_Privacy_Act
# System_and_Organization_Controls
# Information_privacy
# Data_security
# Shadow_IT
# Data_loss_prevention_software

# The days are used to create a date window that should end on today.

# The start date should be N days before today, where N is the value passed to --days.
# Dates must be formatted as YYYYMMDD.
# For example, if today is 2026-04-12 and --days 14 is passed:

# END = 20260412
# START = 20260329
# The final script could run like this.

# Example:

#   python main.py --article Health_Insurance_Portability_and_Accountability_Act --days 14
# Use this endpoint format to fetch daily pageviews:
#   GET https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia.org/all-access/user/{ARTICLE}/daily/{START}/{END}
# After fetching the data, calculate:
# Total pageviews across the period
# Average daily pageviews
# The highest traffic day (date + pageviews)
# A "conversion_count" defined as:
# Number of days where pageviews >= average_daily_pageviews * 1.25

# If conversion_count > 0, send a POST request to a Slack Webhook targeting the #gtm channel
# using a formatted JSON payload {"text": "<message>"}.

# Print:
# The summary metrics
# The HTTP status of the POST request (if triggered)
# A short confirmation of the webhook action

import argparse
import requests
from datetime import datetime, timedelta
import sys

def main():

    allowed_articles = [
        "Health_Insurance_Portability_and_Accountability_Act",
        "General_Data_Protection_Regulation",
        "California_Consumer_Privacy_Act",
        "System_and_Organization_Controls",
        "Information_privacy",
        "Data_security",
        "Shadow_IT",
        "Data_loss_prevention_software"
    ]

    parser = argparse.ArgumentParser(description="Macro Trend Signal Engine")
    parser.add_argument("--article", required=True, choices=allowed_articles)
    parser.add_argument("--days", type=int, required=True)
    args = parser.parse_args()

    article = args.article
    days = args.days
    end_date = datetime.today()
    start_date = end_date - timedelta(days=days)

    end = end_date.strftime('%Y%m%d')
    start = start_date.strftime('%Y%m%d')

    headers = {
        "User-Agent": "SonarSignalEngine/1.0"
    }

    api_url = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia.org/all-access/user/{article}/daily/{start}/{end}"
    
    try:
        response = requests.get(api_url, headers=headers)
        response.raise_for_status()
        payload = response.json()
        items = payload.get('items', [])

        if not items:
            print("No data found.")
            sys.exit(0)

        conversion_count_counter = 0
        top_page_views = 0
        total_pageviews = 0
        top_date = ""

        for item in items:
            total_pageviews += item.get('views', 0)
            
        if items:
            avg_pageviews = total_pageviews / len(items)
        else:
            avg_pageviews = 0

        for item in items:
            views = item.get('views', 0)
            day_date = item.get('timestamp', '')[:8]

            if views > top_page_views:
                top_page_views = views
                top_date = day_date

            if views >= (avg_pageviews * 1.25):
                conversion_count_counter += 1
        
        print(f"Article: {article}")
        print(f"Timeframe: {days} days")
        print(f"Conversion Count: {conversion_count_counter}")
        print(f"Total Page Views: {total_pageviews}")
        print(f"Top Page Views: {top_page_views}")
        print(f"Avg Daily Pageviews: {avg_pageviews:.2f}")
        print(f"Top Date: {top_date}")

        # if conversion_count_counter > 0:
        #     # Replace with your actual Slack Webhook URL for the #gtm channel
        #     slack_webhook_url = os.getenv("SLACK_WEBHOOK_URL")
            
        #     message = (
        #         f"Sonar GTM Alert: Trend Spike Detected\n"
        #         f"Topic: {article}\n"
        #         f"Total Views ({days} days): {total_pageviews}\n"
        #         f"Top Traffic Day: {top_date[:4]}-{top_date[4:6]}-{top_date[6:]} with {top_page_views} views\n"
        #         f"Action Required: Deploy 'Trust-First' content to local targets."
        #     )

        #     post = requests.post(slack_webhook_url, json={"text": message})
        #     post.raise_for_status()

        #     print(f"HTTP status: {post.status_code}")
        #     print("Alert posted to #gtm.")
        # else:
        #     print("No spike detected. Alert suppressed.")

    except requests.exceptions.RequestException as e:
        print(f"API Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"System Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()