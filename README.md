# Bazm-e-Sukhan Automation

Creates two original Urdu poetry post graphics daily.

## Schedule
- 09:00 Pakistan time
- 21:00 Pakistan time
GitHub Actions uses UTC cron times 04:00 and 16:00.

## Output
The output folder receives a 1080x1080 PNG, a matching caption TXT, and LATEST.txt.
Poems are original page content and are not attributed to classical poets.

## Facebook publishing
Metricool Free does not provide the API access required for GitHub Actions to schedule posts directly. Upload or schedule the generated image and caption in Metricool manually for now.

To run immediately, open GitHub Actions, choose **Bazm-e-Sukhan Poetry Posts**, and select **Run workflow**.
