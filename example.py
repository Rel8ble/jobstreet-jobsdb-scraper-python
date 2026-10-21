"""Hiring-signal and salary report from Jobstreet / JobsDB with the Jobstreet & JobsDB Jobs Scraper on Apify.

Pulls the last week's job ads for your keywords in one country, saves them to
jobstreet_jobs.csv, and prints: the companies hiring the most, how many ads come
from agencies, the remote/hybrid share and the published monthly salary range.

Usage:
    pip install -r requirements.txt
    set APIFY_TOKEN=<YOUR_APIFY_TOKEN>      (export on macOS/Linux)
    python example.py PH "virtual assistant" "customer service"
    python example.py MY accountant
"""
import csv
import os
import sys
from collections import Counter

from apify_client import ApifyClient

ACTOR_ID = "rel8ble/jobstreet-jobsdb-scraper"
COUNTRIES = {"MY", "SG", "PH", "ID", "HK", "TH"}
DAYS = 7

token = os.environ.get("APIFY_TOKEN", "<YOUR_APIFY_TOKEN>")
args = sys.argv[1:]
if args and args[0].upper() in COUNTRIES:
    country, queries = args[0].upper(), args[1:]
else:
    country, queries = "MY", args
queries = queries or ["accountant", "software engineer"]

client = ApifyClient(token)
run = client.actor(ACTOR_ID).call(run_input={
    "country": country,
    "searchQueries": queries,
    "postedWithinDays": DAYS,
    "maxItems": 0,          # everything; deep search goes past the sites' 550 cap
    "includeDetails": False,
})
jobs = list(client.dataset(run["defaultDatasetId"]).iterate_items())
jobs = [j for j in jobs if j.get("id")]   # drop the RUN_SUMMARY row if present
print(f"{len(jobs)} ads in the last {DAYS} days on {country} for {queries}\n")

fields = ["id", "title", "company", "advertiserName", "location", "area", "countryCode",
          "workType", "workArrangement", "isRemote", "salaryText", "salaryMin", "salaryMax",
          "salaryCurrency", "salaryPeriod", "classification", "subclassification",
          "listedAt", "url", "sourceQuery"]
with open("jobstreet_jobs.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
    w.writeheader()
    w.writerows(jobs)

companies = Counter(j["company"] for j in jobs if j.get("company"))
agency = sum(1 for j in jobs if j.get("advertiserName") and j.get("company")
             and j["advertiserName"] != j["company"])
flexible = sum(1 for j in jobs if j.get("workArrangement") in ("Hybrid", "Remote"))
paid = [j for j in jobs if j.get("salaryMin") and j.get("salaryPeriod") == "month"]

print("Top employers this week:")
for name, n in companies.most_common(10):
    print(f"  {n:3d}  {name}")
print(f"\n{agency} of {len(jobs)} ads were placed by an agency rather than the employer")
print(f"{flexible} of {len(jobs)} ads are hybrid or remote")
if paid:
    cur = Counter(j.get("salaryCurrency") for j in paid).most_common(1)[0][0]
    rows = [j for j in paid if j.get("salaryCurrency") == cur]
    lo = min(j["salaryMin"] for j in rows)
    hi = max(j.get("salaryMax") or j["salaryMin"] for j in rows)
    print(f"Published monthly salary range on {len(rows)} ads: {cur} {lo:,.0f} - {hi:,.0f}")

print("\nSaved jobstreet_jobs.csv")
