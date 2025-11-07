import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
from urllib.parse import urljoin

BASE_URL = "https://www.freejobalert.com/latest-notifications/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/124.0 Safari/537.36"
}

def get_listing_page(url):
    response = requests.get(url, headers=HEADERS, timeout=20)
    response.raise_for_status()
    return BeautifulSoup(response.text, "lxml")

def parse_jobs(soup):
    jobs = []

    # The page has a large table with job listings under 'Latest Notifications'
    table = soup.find("table")
    if not table:
        print("No table found! Check page structure.")
        return jobs

    rows = table.find_all("tr")
    for row in rows[1:]:  # Skip header
        cols = row.find_all("td")
        if len(cols) >= 2:
            job_title = cols[0].get_text(strip=True)
            link_tag = cols[0].find("a")
            detail_link = urljoin(BASE_URL, link_tag["href"]) if link_tag else ""
            publish_date = cols[1].get_text(strip=True)
            jobs.append({
                "Job Title": job_title,
                "Publish Date": publish_date,
                "Location": "India",
                "Detail Link": detail_link
            })
    return jobs

def main():
    print("Fetching:", BASE_URL)
    soup = get_listing_page(BASE_URL)
    jobs = parse_jobs(soup)

    if not jobs:
        print("⚠️ No jobs found — maybe structure changed.")
    else:
        df = pd.DataFrame(jobs)
        df.to_csv("public_job_listings.csv", index=False, encoding="utf-8-sig")
        print(f"✅ Saved {len(df)} job listings to public_job_listings.csv")

if __name__ == "__main__":
    main()
