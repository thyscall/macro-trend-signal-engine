# Macro-Trend Signal Engine

This is an automated, serverless Python system that monitors public macro-environmental data (via the Wikimedia Pageviews API) to detect sudden surges in top-of-funnel market curiosity. 

I built this because traditional "intent data" is reactive, not proactive. By the time an account shows up on an intent platform, they are already evaluating vendors. This tool acts as an early-warning system. It catches market waves during the education phase, allowing GTM teams to proactively trigger campaigns before competitors even realize the market has shifted.

### Project Scope

This project is a targeted trend-detection engine designed to run autonomously and trigger downstream GTM automations. The workflow operates in four phases:

* **Automated Intake:** Triggered via a scheduled CRON job (e.g., Mon/Wed/Fri), passing target topics (e.g., `Wealth_management`) and a dynamic lookback window (e.g., 14 days) via CLI arguments.
* **Signal Extraction:** Interfaces with the public Wikimedia REST API to fetch daily, user-level traffic data for the specified category.
* **Threshold Processing:** Calculates baseline averages and identifies "surge days" — specifically, days where traffic volume spikes 25% or more above the moving average.
* **Payload Delivery:** Compiles a structured JSON payload of summary metrics and spike counts, forwarding it via POST request to a webhook (e.g., Make, Zapier) to trigger real-time GTM plays.

### Business Impact: The Early-Mover Advantage

Revenue operations and marketing teams usually rely on internal, bottom-of-funnel data. This system automates the detection of top-of-funnel, macro-environmental shifts.

When public research around an industry topic spikes, it signals a broader market event (e.g., regulatory news, economic shifts). By pushing this verified signal to a webhook, this script allows:
1. **Demand Generation** to aggressively bid on trending keywords while CPC is low and relevance is high.
2. **Sales Development (SDRs)** to inject highly relevant, timely hooks into their outbound sequences (e.g., *"Noticed the massive surge in market chatter around X this week..."*).
3. **Product Marketing** to deploy topical thought-leadership content exactly when market curiosity peaks.

### Architecture & Deployment

This tool is designed to be completely hands-off. It utilizes **GitHub Actions** to schedule and execute the script on a predefined cadence, requiring zero manual intervention.

```mermaid
graph TD
    Z[GitHub Actions CRON: M/W/F] --> A
    A[CLI Input: Target Article & Day Window] --> B[Wikimedia REST API]
    B -->|Daily Pageviews Array| C{Data Processing Engine}
    C --> D[Calculate Avg Daily Views]
    C --> E[Identify Highest Traffic Day]
    C --> F[Count Spikes >= 1.25x Avg]
    D --> G[Construct JSON Payload]
    E --> G
    F --> G
    G --> H[POST to Webhook Endpoint]
    H --> I[Downstream GTM Automation]
    I -.-> J[Slack #sales-triggers]
    I -.-> K[HubSpot List Updates]
    I -.-> L[Dynamic Ad Budgets]